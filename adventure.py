"""A small, testable command-line adventure game."""

from dataclasses import dataclass, field
from typing import Callable


@dataclass
class GameState:
    scene: str = "crossroads"
    inventory: set[str] = field(default_factory=set)
    score: int = 0
    ending: str | None = None


InputFunction = Callable[[str], str]
OutputFunction = Callable[[str], None]


def choose(
    prompt: str,
    options: dict[str, str],
    input_fn: InputFunction,
    output_fn: OutputFunction,
) -> str:
    """Display options and return a valid choice, retrying invalid input."""
    for key, label in options.items():
        output_fn(f"{key}. {label}")

    while True:
        choice = input_fn(prompt).strip()
        if choice in options:
            return choice
        output_fn(f"Please enter one of: {', '.join(options)}.")


def run_game(
    input_fn: InputFunction | None = None,
    output_fn: OutputFunction | None = None,
) -> GameState:
    """Play the adventure and return its final state.

    Custom input and output functions make the game easy to run in tests.
    """
    read = input if input_fn is None else input_fn
    write = print if output_fn is None else output_fn
    state = GameState()

    while state.ending is None:
        if state.scene == "crossroads":
            write("At the crossroads, a shadowy forest lies west and a moonlit shrine east.")
            choice = choose("Where will you go? ", {
                "1": "Enter the forest",
                "2": "Visit the moon shrine",
            }, read, write)
            state.scene = "forest" if choice == "1" else "shrine"

        elif state.scene == "forest":
            write("The forest path splits beside a key glinting in the moss and a dark bog.")
            choice = choose("What will you do? ", {
                "1": "Take the iron key and head to the shrine",
                "2": "Follow the bog path",
            }, read, write)
            if choice == "1":
                state.inventory.add("iron key")
                state.score += 1
                state.scene = "shrine"
            else:
                state.ending = "game_over"

        elif state.scene == "shrine":
            write("An ancient shrine hums softly. A moon charm rests on its altar.")
            choice = choose("What will you do? ", {
                "1": "Take the charm and enter the cave",
                "2": "Leave the charm and go to the tower",
            }, read, write)
            if choice == "1":
                state.inventory.add("moon charm")
                state.score += 2
                state.scene = "cave"
            else:
                state.scene = "tower"

        elif state.scene == "cave":
            write("A cave opens beneath the hill. Strange markings cover its walls.")
            choice = choose("What will you do? ", {
                "1": "Explore the markings",
                "2": "Skip the cave and go to the tower",
            }, read, write)
            if choice == "1":
                state.inventory.add("star map")
                state.score += 3
            state.scene = "tower"

        elif state.scene == "tower":
            write("At the tower, a locked iron gate stands beside a narrow well.")
            choice = choose("What will you do? ", {
                "1": "Try the iron gate",
                "2": "Descend into the well",
            }, read, write)
            if choice == "1":
                if "iron key" in state.inventory:
                    state.ending = "victory"
                else:
                    state.ending = "game_over"
            else:
                state.scene = "well"

        elif state.scene == "well":
            write("At the bottom of the well, a sealed door glows in the darkness.")
            choice = choose("What will you do? ", {
                "1": "Open the glowing door",
                "2": "Climb back out",
            }, read, write)
            if choice == "1":
                if {"moon charm", "star map"} <= state.inventory:
                    state.ending = "secret"
                else:
                    state.ending = "game_over"
            else:
                state.ending = "victory"

        else:
            raise RuntimeError(f"Unknown scene: {state.scene}")

    endings = {
        "victory": "Victory! You escaped the tower with its treasure.",
        "secret": "Secret ending! The map and charm reveal the hidden kingdom.",
        "game_over": "Game over. Your adventure ends in darkness.",
    }
    write(endings[state.ending])
    return state


if __name__ == "__main__":
    run_game()
