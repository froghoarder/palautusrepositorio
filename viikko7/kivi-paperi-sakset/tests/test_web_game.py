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

    def test_game_ends_when_first_player_reaches_three_wins_with_two_win_lead(self):
        game = GameSession("players")

        for kierros in range(3):
            result = game.pelaa_kierros("k", "s")
            if kierros < 2:
                self.assertFalse(result["game_over"])
                self.assertIsNone(result["winner"])

        self.assertTrue(result["game_over"])
        self.assertEqual(result["winner"], "first")
        self.assertEqual(result["score"]["ekan_pisteet"], 3)
        self.assertEqual(result["score"]["tokan_pisteet"], 0)

        with self.assertRaises(ValueError):
            game.pelaa_kierros("k", "s")

    def test_game_does_not_end_when_scores_are_tied(self):
        game = GameSession("players")

        game.pelaa_kierros("k", "s")
        game.pelaa_kierros("k", "s")
        game.pelaa_kierros("k", "p")
        result = game.pelaa_kierros("k", "p")

        self.assertEqual(result["score"]["ekan_pisteet"], 2)
        self.assertEqual(result["score"]["tokan_pisteet"], 2)
        self.assertFalse(result["game_over"])
        self.assertIsNone(result["winner"])

    def test_game_ends_after_first_player_restores_two_win_lead(self):
        game = GameSession("players")

        game.pelaa_kierros("k", "s")
        game.pelaa_kierros("k", "s")
        game.pelaa_kierros("k", "p")
        game.pelaa_kierros("k", "p")
        result = game.pelaa_kierros("k", "s")

        self.assertEqual(result["score"]["ekan_pisteet"], 3)
        self.assertEqual(result["score"]["tokan_pisteet"], 2)
        self.assertFalse(result["game_over"])

        result = game.pelaa_kierros("k", "s")

        self.assertTrue(result["game_over"])
        self.assertEqual(result["winner"], "first")
        self.assertEqual(result["score"]["ekan_pisteet"], 4)
        self.assertEqual(result["score"]["tokan_pisteet"], 2)

    def test_game_ends_when_second_player_reaches_three_wins_with_two_win_lead(self):
        game = GameSession("players")

        for kierros in range(3):
            result = game.pelaa_kierros("k", "p")
            if kierros < 2:
                self.assertFalse(result["game_over"])
                self.assertIsNone(result["winner"])

        self.assertTrue(result["game_over"])
        self.assertEqual(result["winner"], "second")
        self.assertEqual(result["score"]["ekan_pisteet"], 0)
        self.assertEqual(result["score"]["tokan_pisteet"], 3)

    def test_game_continues_until_two_win_lead_is_reached(self):
        game = GameSession("players")

        for _ in range(3):
            game.pelaa_kierros("k", "s")
            game.pelaa_kierros("k", "p")

        result = game.pelaa_kierros("k", "s")

        self.assertEqual(result["score"]["ekan_pisteet"], 4)
        self.assertEqual(result["score"]["tokan_pisteet"], 3)
        self.assertFalse(result["game_over"])

        result = game.pelaa_kierros("k", "s")

        self.assertTrue(result["game_over"])
        self.assertEqual(result["winner"], "first")

    def test_draw_does_not_change_or_end_the_game(self):
        game = GameSession("players")

        result = game.pelaa_kierros("k", "k")

        self.assertEqual(result["outcome"], "draw")
        self.assertEqual(result["score"]["tasapelit"], 1)
        self.assertFalse(result["game_over"])
        self.assertIsNone(result["winner"])
