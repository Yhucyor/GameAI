from __future__ import annotations

from typing import Dict, Iterable, List, Mapping, Sequence, Tuple, TypeVar

from core.action import Action
from core.environment import ACTION_DELTAS, apply_grid_action


Position = Tuple[int, int]
T = TypeVar("T")

CARDINAL_ACTIONS = (Action.UP, Action.DOWN, Action.LEFT, Action.RIGHT)

OPPOSITE_ACTION = {
    Action.UP: Action.DOWN,
    Action.DOWN: Action.UP,
    Action.LEFT: Action.RIGHT,
    Action.RIGHT: Action.LEFT,
}
ACTION_BY_DELTA = {
    delta: action
    for action, delta in ACTION_DELTAS.items()
    if action in CARDINAL_ACTIONS
}


def manhattan(start: Position, goal: Position) -> int:
    return abs(start[0] - goal[0]) + abs(start[1] - goal[1])


def pos_to_action(pos: Position, next_pos: Position) -> Action:
    delta = next_pos[0] - pos[0], next_pos[1] - pos[1]
    return ACTION_BY_DELTA.get(delta, Action.STAY)


def first_step_action(start: Position, path: Sequence[Position]) -> Action:
    return pos_to_action(start, path[1]) if len(path) >= 2 else Action.STAY


def minimum_step_cost(state) -> float:
    costs = [cost for cost in (state.costs or {}).values() if 0 < cost < 3.0]
    return min(costs, default=1.0)


def neighbors_without_cat(state, pos: Position) -> List[Position]:
    cat_pos = getattr(state, "cat_pos", None)
    return [neighbor for neighbor in state.get_neighbors(pos) if neighbor != cat_pos]


def legal_cardinal_actions(state, include_stay: bool = True) -> List[Action]:
    actions = [
        action
        for action in CARDINAL_ACTIONS
        if apply_grid_action(
            state.jerry_pos, action, state.walls, state.grid_size
        ) != state.jerry_pos
    ]
    if include_stay:
        actions.append(Action.STAY)
    return actions


def walkable_cells(state) -> List[Position]:
    return [
        (row, column)
        for row in range(state.grid_size)
        for column in range(state.grid_size)
        if (row, column) not in state.walls
    ]


def within_jump_limit(state, current: Position, neighbor: Position, max_jump: int = 3) -> bool:
    if neighbor[0] >= current[0]:
        return True
    ground_row = current[0]
    while ground_row < state.grid_size and (ground_row, current[1]) not in state.walls:
        ground_row += 1
    return ground_row - neighbor[0] <= max_jump


def next_unassigned(assignment: Mapping[int, T], max_time: int) -> int | None:
    return next((time for time in range(max_time + 1) if time not in assignment), None)


def clone_domains(domains: Mapping[int, Iterable[Position]]) -> Dict[int, List[Position]]:
    return {time: list(values) for time, values in domains.items()}


def local_search_neighbors(state, pos: Position) -> List[Position]:
    neighbors = neighbors_without_cat(state, pos)
    reverse_action = OPPOSITE_ACTION.get(getattr(state, "last_action", None))
    if reverse_action is None:
        return neighbors

    previous_pos = apply_grid_action(pos, reverse_action, state.walls, state.grid_size)
    filtered = [neighbor for neighbor in neighbors if neighbor != previous_pos]
    return filtered or neighbors
