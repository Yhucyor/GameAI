from core.ai_evaluator import AIEvaluator
from core.game_engine import GameEngine
from core.game_state import GameState


def make_state(start, goal, grid_size, walls=(), costs=None):
    return GameState(
        jerry_pos=start,
        jerry_hp=3,
        jerry_max_hp=3,
        jerry_stunned_turns=0,
        enemies=(),
        walls=frozenset(walls),
        cheese_pos=goal,
        grid_size=grid_size,
        costs=costs,
    )


def path_cost(state, path):
    return sum(state.get_cost(position) for position in path[1:])


def assert_valid_path(state, path):
    assert path[0] == state.jerry_pos
    for current, following in zip(path, path[1:]):
        assert following in state.get_neighbors(current)


def test_uninformed_algorithms_find_path_and_terminate_on_failure():
    open_state = make_state((0, 0), (2, 2), 3)
    blocked_state = make_state(
        (0, 0), (2, 2), 3, walls={(0, 1), (1, 0)}
    )

    for name in ('BFS', 'DFS', 'UCS'):
        success = AIEvaluator.run(name, open_state)
        failure = AIEvaluator.run(name, blocked_state)
        assert success.success
        assert_valid_path(open_state, success.path)
        assert not failure.success
        assert failure.path == ()


def test_ucs_uses_real_cost_while_bfs_uses_fewest_steps():
    costs = {
        (1, 1): 2.5,
        (1, 2): 2.5,
        (0, 0): 0.5,
        (0, 1): 0.5,
        (0, 2): 0.5,
        (0, 3): 0.5,
    }
    state = make_state((1, 0), (1, 3), 4, costs=costs)

    bfs = AIEvaluator.run('BFS', state)
    ucs = AIEvaluator.run('UCS', state)

    assert len(bfs.path) < len(ucs.path)
    assert path_cost(state, ucs.path) < path_cost(state, bfs.path)


def test_informed_cost_searches_choose_cheapest_route():
    costs = {
        (1, 1): 2.5,
        (1, 2): 2.5,
        (0, 0): 0.5,
        (0, 1): 0.5,
        (0, 2): 0.5,
        (0, 3): 0.5,
    }
    state = make_state((1, 0), (1, 3), 4, costs=costs)
    ucs = AIEvaluator.run('UCS', state)

    for name in ('A*', 'IDA*'):
        result = AIEvaluator.run(name, state)
        assert result.success
        assert_valid_path(state, result.path)
        assert path_cost(state, result.path) == path_cost(state, ucs.path)


def test_all_level_two_algorithms_are_connected_to_real_map():
    engine = GameEngine('src/maps/levels/level_2.json')
    for name in ('Greedy Best-First', 'A*', 'IDA*'):
        result = AIEvaluator.run(name, engine.state, engine)
        assert result.success, (name, result.error)
        assert_valid_path(engine.state, result.path)


def test_stochastic_local_search_is_reproducible_and_bounded():
    engine = GameEngine('src/maps/levels/level_3.json')
    for name in ('Simulated Annealing', 'Local Beam Search'):
        first = AIEvaluator.run(name, engine.state, engine, seed=7)
        second = AIEvaluator.run(name, engine.state, engine, seed=7)
        assert first.path == second.path
        assert first.visited == second.visited
        assert len(first.visited) <= 1500
        assert_valid_path(engine.state, first.path)


def test_three_local_search_algorithms_report_finite_outcomes():
    engine = GameEngine('src/maps/levels/level_3.json')
    for name in ('Hill Climbing', 'Simulated Annealing', 'Local Beam Search'):
        result = AIEvaluator.run(name, engine.state, engine, seed=0)
        assert result.error is None
        assert result.path
        assert_valid_path(engine.state, result.path)
        assert result.success == (result.path[-1] == engine.state.cheese_pos)
