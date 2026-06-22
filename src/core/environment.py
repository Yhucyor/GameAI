from core.action import Action


ACTION_DELTAS = {
    Action.UP: (-1, 0),
    Action.DOWN: (1, 0),
    Action.LEFT: (0, -1),
    Action.RIGHT: (0, 1),
    Action.STAY: (0, 0),
}


def apply_grid_action(position, action, walls, grid_size):
    """Apply one cardinal action; blocked actions leave the agent in place."""
    row, column = position
    delta_row, delta_column = ACTION_DELTAS.get(action, (0, 0))
    candidate = row + delta_row, column + delta_column
    if (0 <= candidate[0] < grid_size
            and 0 <= candidate[1] < grid_size
            and candidate not in walls):
        return candidate
    return position


def nondeterministic_outcomes(position, action, walls, grid_size):
    """Wind model: an intended move either succeeds or leaves Jerry in place."""
    moved = apply_grid_action(position, action, walls, grid_size)
    if moved == position:
        return (position,)
    return moved, position


def visible_positions(position, grid_size, radius):
    row, column = position
    visible = set()
    for delta_row in range(-radius, radius + 1):
        for delta_column in range(-radius, radius + 1):
            if abs(delta_row) + abs(delta_column) > radius:
                continue
            candidate = row + delta_row, column + delta_column
            if 0 <= candidate[0] < grid_size and 0 <= candidate[1] < grid_size:
                visible.add(candidate)
    return frozenset(visible)
