import unittest

from adventure import run_game


class AdventureTests(unittest.TestCase):
    def play(self, choices):
        remaining = iter(choices)
        output = []

        def input_fn(_prompt):
            return next(remaining)

        state = run_game(input_fn=input_fn, output_fn=output.append)
        return state, output

    def test_victory_path_tracks_inventory_and_score(self):
        state, output = self.play(["1", "1", "1", "2", "1"])

        self.assertEqual(state.ending, "victory")
        self.assertEqual(state.inventory, {"iron key", "moon charm"})
        self.assertEqual(state.score, 3)
        self.assertIn("Victory!", output[-1])

    def test_secret_ending_requires_charm_and_map(self):
        state, output = self.play(["1", "1", "1", "1", "2", "1"])

        self.assertEqual(state.ending, "secret")
        self.assertEqual(state.inventory, {"iron key", "moon charm", "star map"})
        self.assertEqual(state.score, 6)
        self.assertIn("Secret ending!", output[-1])

    def test_bog_path_is_game_over(self):
        state, output = self.play(["1", "2"])

        self.assertEqual(state.ending, "game_over")
        self.assertEqual(state.inventory, set())
        self.assertIn("Game over.", output[-1])

    def test_invalid_input_is_rejected_then_valid_choice_is_used(self):
        state, output = self.play(["not a choice", "1", "2", "2", "1"])

        self.assertIn("Please enter one of: 1, 2.", output)
        self.assertEqual(state.ending, "game_over")
        self.assertEqual(state.inventory, set())
        self.assertEqual(state.score, 0)

    def test_well_door_without_both_clues_is_game_over(self):
        state, _output = self.play(["2", "2", "1"])

        self.assertEqual(state.ending, "game_over")
        self.assertEqual(state.inventory, set())


if __name__ == "__main__":
    unittest.main()
