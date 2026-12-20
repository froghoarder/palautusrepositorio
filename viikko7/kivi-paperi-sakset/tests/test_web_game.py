import unittest

from web_server import GameSession


class TestGameSession(unittest.TestCase):
    def test_all_game_modes_play_a_round(self):
        for mode in ("players", "computer", "smart-computer"):
            with self.subTest(mode=mode):
                game = GameSession(mode)
                opponent_move = "s" if mode == "players" else None

                result = game.pelaa_kierros("k", opponent_move)

                self.assertIn(result["opponent_move"], ("k", "p", "s"))
                self.assertIn(result["outcome"], ("first", "second", "draw"))
                self.assertEqual(
                    sum(result["score"].values()),
                    1,
                )

    def test_player_moves_use_the_existing_scorekeeper(self):
        game = GameSession("players")

        result = game.pelaa_kierros("k", "s")

        self.assertEqual(result["outcome"], "first")
        self.assertEqual(result["score"]["ekan_pisteet"], 1)
        self.assertEqual(result["score"]["tokan_pisteet"], 0)

    def test_invalid_moves_do_not_change_the_score(self):
        game = GameSession("players")

        with self.assertRaises(ValueError):
            game.pelaa_kierros("invalid", "k")

        with self.assertRaises(ValueError):
            game.pelaa_kierros("k", "invalid")

        self.assertEqual(
            game.peli.pelitilanne(),
            {"ekan_pisteet": 0, "tokan_pisteet": 0, "tasapelit": 0},
        )

    def test_game_ends_after_five_first_player_wins(self):
        game = GameSession("players")

        for _ in range(5):
            result = game.pelaa_kierros("k", "s")

        self.assertTrue(result["game_over"])
        self.assertEqual(result["winner"], "first")
        self.assertEqual(result["score"]["ekan_pisteet"], 5)

        with self.assertRaises(ValueError):
            game.pelaa_kierros("k", "s")
