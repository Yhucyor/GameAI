from core.ai_evaluator import AIEvaluator
from core.game_engine import GameEngine


def test_evaluator_returns_normalized_success_result():
    engine = GameEngine('src/maps/levels/level_1.json')
    result = AIEvaluator.run('BFS', engine.state, engine)

    assert result.algorithm == 'BFS'
    assert result.group == 'Uninformed Search'
    assert result.success
    assert result.path[0] == engine.state.jerry_pos
    assert result.path[-1] == engine.state.cheese_pos
    assert result.elapsed_ms >= 0
    assert result.path_cost > 0


def test_unavailable_algorithm_returns_explicit_failure(monkeypatch):
    from agents.registry import AlgorithmSpec, _BY_NAME
    dummy_spec = AlgorithmSpec('FakeAlgo', 'FakeGroup', 1, None)
    monkeypatch.setitem(_BY_NAME, 'fakealgo', dummy_spec)
    
    engine = GameEngine('src/maps/levels/level_6.json')
    result = AIEvaluator.run('FakeAlgo', engine.state, engine)

    assert result.algorithm == 'FakeAlgo'
    assert not result.success
    assert result.error and 'chưa được cài đặt' in result.error


def test_best_result_keeps_legacy_unpacking_contract():
    engine = GameEngine('src/maps/levels/level_1.json')
    result = AIEvaluator.evaluate(['DFS', 'BFS'], engine.state, engine)
    name, path, visited, success = result

    assert name == result.algorithm
    assert path == list(result.path)
    assert visited == list(result.visited)
    assert success is result.success
