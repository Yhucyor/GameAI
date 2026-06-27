from dataclasses import dataclass
from typing import Iterator, Optional, Tuple


Position = Tuple[int, int]


@dataclass(frozen=True)
class SearchResult:
    """Common result returned by every algorithm through ``AIEvaluator``."""

    algorithm: str
    group: str
    path: Tuple[Position, ...] = ()
    visited: Tuple[Position, ...] = ()
    success: bool = False
    elapsed_ms: float = 0.0
    path_cost: float = 0.0
    error: Optional[str] = None
    history_states: Optional[tuple] = None
    actions: Tuple = ()

    def __iter__(self) -> Iterator:
        """Keep the legacy four-value unpacking API used by the visualizer."""
        yield self.algorithm
        yield list(self.path)
        yield list(self.visited)
        yield self.success
