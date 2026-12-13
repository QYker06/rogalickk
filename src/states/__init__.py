"""Экраны игры."""

from states.character_select import CharacterSelectState
from states.game_over import GameOverState
from states.gameplay import GameplayState
from states.help_screen import HelpState
from states.main_menu import MainMenuState
from states.pause import PauseState
from states.slot_select import SlotSelectState
from states.spawn import SpawnState

# Все экраны игры: имя -> класс
STATES = {
    "main_menu": MainMenuState,
    "help": HelpState,
    "slot_select": SlotSelectState,
    "character_select": CharacterSelectState,
    "spawn": SpawnState,
    "gameplay": GameplayState,
    "game_over": GameOverState,
    "pause": PauseState,
}
