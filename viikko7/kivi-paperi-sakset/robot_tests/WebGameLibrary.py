import json
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


ROBOT_LIBRARY_SCOPE = "SUITE"

_SERVER = None
_BASE_URL = None
_PROJECT_ROOT = Path(__file__).resolve().parent.parent


class WebGameLibrary:
    def start_server(self):
        global _SERVER, _BASE_URL

        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]

        _BASE_URL = f"http://127.0.0.1:{port}"
        _SERVER = subprocess.Popen(
            [
                sys.executable,
                str(_PROJECT_ROOT / "src" / "web_server.py"),
                "--host",
                "127.0.0.1",
                "--port",
                str(port),
            ],
            cwd=_PROJECT_ROOT,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        for _ in range(50):
            if _SERVER.poll() is not None:
                raise AssertionError("Web-palvelin loppui ennen kuin se käynnistyi.")
            try:
                with urllib.request.urlopen(f"{_BASE_URL}/", timeout=0.2) as response:
                    if response.status == 200:
                        return
            except (urllib.error.URLError, TimeoutError):
                time.sleep(0.1)

        raise AssertionError("Web-palvelin ei käynnistynyt.")

    def stop_server(self):
        global _SERVER
        if _SERVER is not None:
            _SERVER.terminate()
            _SERVER.wait(timeout=5)
            _SERVER = None

    def get_page(self, path="/"):
        with urllib.request.urlopen(f"{_BASE_URL}{path}", timeout=2) as response:
            return response.status, response.read().decode("utf-8")

    def create_game(self, mode):
        status, payload = self._request("/api/games", "POST", {"mode": mode})
        return status, payload

    def play_round(self, game_id, move, opponent_move=None):
        payload = {"move": move}
        if opponent_move is not None:
            payload["opponent_move"] = opponent_move
        return self._request(f"/api/games/{game_id}/rounds", "POST", payload)

    def delete_game(self, game_id):
        return self._request(f"/api/games/{game_id}", "DELETE")

    def _request(self, path, method, payload=None):
        body = None
        headers = {}
        if payload is not None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            headers["Content-Type"] = "application/json"

        request = urllib.request.Request(
            f"{_BASE_URL}{path}",
            data=body,
            headers=headers,
            method=method,
        )

        try:
            with urllib.request.urlopen(request, timeout=2) as response:
                status = response.status
                response_body = response.read().decode("utf-8")
        except urllib.error.HTTPError as error:
            status = error.code
            response_body = error.read().decode("utf-8")

        return status, json.loads(response_body)
