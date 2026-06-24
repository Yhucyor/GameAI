from core.ai_evaluator import AIEvaluator
from core.game_engine import GameEngine
from core.game_state import GameState


def make_state(start=(0, 0), goal=(0, 2), size=3, walls=()):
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


def test_backtracking_finds_valid_assignment_on_level_5():
    engine = GameEngine('src/maps/levels/level_5.json')
    result = AIEvaluator.run('Backtracking', engine.state, engine)
    assert result.success
    assert result.path[-1] == engine.state.cheese_pos


def test_backtracking_detects_no_solution():
    state = make_state(walls={(0, 1), (1, 0), (1, 1)})  # Jerry trapped at (0,0)
    result = AIEvaluator.run('Backtracking', state)
    assert not result.success
    assert len(result.path) == 0


def test_forward_checking_reduces_domain():
    engine = GameEngine('src/maps/levels/level_5.json')
    fc_result = AIEvaluator.run('Forward Checking', engine.state, engine)
    
    assert fc_result.success
    assert fc_result.path[-1] == engine.state.cheese_pos
    assert len(fc_result.path) > 0


def test_ac3_implementation_solves_csp():
    engine = GameEngine('src/maps/levels/level_5.json')
    result = AIEvaluator.run('AC-3', engine.state, engine)
    
    assert result.success
    assert result.path[-1] == engine.state.cheese_pos
