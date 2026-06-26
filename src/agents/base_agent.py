from abc import ABC, abstractmethod

from core.action import Action
from core.game_state import GameState


class BaseAgent(ABC):
    """Common interface for every AI algorithm."""

    @abstractmethod
    def get_action(self, state: GameState) -> Action:
        """Return the next action for the given immutable game state."""

    def get_visited_log(self) -> list:
        return getattr(self, "_visited_log", [])
