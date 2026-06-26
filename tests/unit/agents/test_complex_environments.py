from dataclasses import replace

from core.action import Action
from core.ai_evaluator import AIEvaluator
from core.environment import nondeterministic_outcomes
from core.game_engine import GameEngine
from core.game_state import GameState


def make_state(start=(2, 0), goal=(2, 4), size=5, walls=()):
    return GameState(
        jerry_pos=start,
        jerry_hp=3,
        jerry_max_hp=3,
        jerry_stunned_turns=0,
        enemies=(),
        walls=frozenset(walls),
        cheese_pos=goal,
        grid_size=size,
        costs={},
        vision_radius=1,
    )


def assert_valid_path(state, path):
    assert path[0] == state.jerry_pos
    assert path[-1] == state.cheese_pos
    for current, following in zip(path, path[1:]):
        assert following in state.get_neighbors(current) or following == current


def test_level_four_exposes_fog_and_local_observation():
    engine = GameEngine('src/maps/levels/level_4.json', enable_wind=False)
    state = engine.state

    assert state.fog_cells
    visible = state.get_visible_positions()
    assert state.jerry_pos in visible
    assert all(
        abs(row - state.jerry_pos[0]) + abs(column - state.jerry_pos[1]) <= 2
        for row, column in visible
    )


def test_seeded_wind_can_block_or_allow_the_same_horizontal_move():
    blocked_engine = GameEngine('src/maps/levels/level_4.json', seed=1)
    moved_engine = GameEngine('src/maps/levels/level_4.json', seed=0)
    blocked_engine.state = replace(blocked_engine.state, jerry_pos=(11, 5), jerry_velocity_y=0)
    moved_engine.state = replace(moved_engine.state, jerry_pos=(11, 5), jerry_velocity_y=0)

    blocked = blocked_engine.step(Action.RIGHT)
    moved = moved_engine.step(Action.RIGHT)

    assert blocked.jerry_pos == (11, 5)
    assert moved.jerry_pos == (11, 6)


def test_wind_transition_model_contains_move_and_stay_outcomes():
    state = make_state(start=(2, 2), goal=(2, 4))
    outcomes = nondeterministic_outcomes(
        state.jerry_pos, Action.RIGHT, state.walls, state.grid_size
    )
    assert outcomes == ((2, 3), (2, 2))


def test_partial_observation_replans_around_discovered_walls():
    state = make_state(walls={(1, 2), (2, 2), (3, 2)})
    result = AIEvaluator.run('Partial Observation', state)

    assert result.success
    assert_valid_path(state, result.path)
    assert len(result.visited) <= 2000


def test_no_observation_localizes_on_small_open_scenario():
    state = make_state(start=(4, 4), goal=(2, 2), size=5)
    result = AIEvaluator.run('No Observation', state)

    assert result.success
    assert_valid_path(state, result.path)
    assert len(result.visited) <= 120


def test_and_or_builds_a_bounded_conditional_plan():
    state = make_state(walls={(1, 2), (2, 2), (3, 2)})
    result = AIEvaluator.run('AND-OR Search', state)

    assert result.success
    assert_valid_path(state, result.path)
    assert len(result.visited) <= 2000


def test_all_group_four_algorithms_finish_on_main_level():
    engine = GameEngine('src/maps/levels/level_4.json', enable_wind=False)
    for name in ('Partial Observation', 'No Observation', 'AND-OR Search'):
        result = AIEvaluator.run(name, engine.state, engine)
        assert result.error is None
        assert len(result.visited) <= 2000
