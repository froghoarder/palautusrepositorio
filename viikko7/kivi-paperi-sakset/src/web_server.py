import argparse
import json
import re
import secrets
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from peli_tehdas import luo_peli


WEB_ROOT = Path(__file__).resolve().parent.parent / "web"
GAME_CHOICES = {
    "players": "a",
    "computer": "b",
    "smart-computer": "c",
}
MAX_REQUEST_SIZE = 16_384
SESSIONS = {}
SESSIONS_LOCK = threading.Lock()


class APIError(Exception):
    def __init__(self, status, message):
        self.status = status
        self.message = message


class GameSession:
    def __init__(self, mode):
        self.mode = mode
        self.peli = luo_peli(GAME_CHOICES[mode])
        if self.peli is None:
            raise RuntimeError(f"Peliä ei voitu luoda pelimuodolle {mode}.")

    def pelaa_kierros(self, ekan_siirto, tokan_siirto=None):
        before = self.peli.pelitilanne()
        opponent_move = self.peli.pelaa_kierros(ekan_siirto, tokan_siirto)
        score = self.peli.pelitilanne()

        if score["tasapelit"] > before["tasapelit"]:
            outcome = "draw"
        elif score["ekan_pisteet"] > before["ekan_pisteet"]:
            outcome = "first"
        else:
            outcome = "second"

        return {
            "opponent_move": opponent_move,
            "outcome": outcome,
            "score": score,
            "game_over": self.peli.peli_paattynyt(),
            "winner": self.peli.voittaja(),
        }


class KPSRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_ROOT), **kwargs)

    def do_GET(self):
        if urlsplit(self.path).path.startswith("/api/"):
            self._send_json(404, {"error": "API-reittiä ei löydy."})
            return
        super().do_GET()

    def do_POST(self):
        try:
            payload = self._read_json()
            status, response = self._handle_post(urlsplit(self.path).path, payload)
        except APIError as error:
            self._send_json(error.status, {"error": error.message})
            return

        self._send_json(status, response)

    def do_DELETE(self):
        match = re.fullmatch(r"/api/games/([A-Za-z0-9_-]+)", urlsplit(self.path).path)
        if match is None:
            self._send_json(404, {"error": "Peliä ei löydy."})
            return

        with SESSIONS_LOCK:
            if SESSIONS.pop(match.group(1), None) is None:
                self._send_json(404, {"error": "Peliä ei löydy."})
                return

        self._send_json(200, {"ok": True})

    def _read_json(self):
        try:
            content_length = int(self.headers.get("Content-Length", ""))
        except ValueError as error:
            raise APIError(400, "Pyynnön sisältö puuttuu tai on virheellinen.") from error

        if content_length < 0 or content_length > MAX_REQUEST_SIZE:
            raise APIError(413, "Pyynnön sisältö on liian suuri.")

        try:
            payload = json.loads(self.rfile.read(content_length))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise APIError(400, "Pyynnön sisältö ei ole kelvollista JSON-muotoa.") from error

        if not isinstance(payload, dict):
            raise APIError(400, "Pyynnön sisällön tulee olla JSON-olio.")

        return payload

    def _handle_post(self, path, payload):
        if path == "/api/games":
            mode = payload.get("mode")
            if mode not in GAME_CHOICES:
                raise APIError(400, "Valitse kelvollinen pelimuoto.")

            session_id = secrets.token_urlsafe(18)
            session = GameSession(mode)
            with SESSIONS_LOCK:
                SESSIONS[session_id] = session

            return 201, {
                "id": session_id,
                "mode": mode,
                "score": session.peli.pelitilanne(),
                "game_over": False,
                "winner": None,
            }

        match = re.fullmatch(r"/api/games/([A-Za-z0-9_-]+)/rounds", path)
        if match is None:
            raise APIError(404, "API-reittiä ei löydy.")

        session_id = match.group(1)
        with SESSIONS_LOCK:
            session = SESSIONS.get(session_id)
            if session is None:
                raise APIError(404, "Peliä ei löydy.")

            first_move = payload.get("move")
            opponent_move = payload.get("opponent_move")
            if session.mode == "players" and not isinstance(opponent_move, str):
                raise APIError(400, "Toisen pelaajan siirto puuttuu.")

            try:
                result = session.pelaa_kierros(first_move, opponent_move)
            except ValueError as error:
                raise APIError(400, str(error)) from error

        return 200, result

    def _send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def main():
    parser = argparse.ArgumentParser(description="Kivi-paperi-sakset web-käyttöliittymä")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), KPSRequestHandler)
    print(f"Avaa selaimessa http://{args.host}:{server.server_port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nPalvelin pysäytetty.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
