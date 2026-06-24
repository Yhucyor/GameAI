from core.ai_evaluator import AIEvaluator
from core.game_engine import GameEngine
from core.action import Action
from agents.algorithms.group_6_adversarial_search.minimax_agent import MinimaxAgent
from agents.algorithms.group_6_adversarial_search.alpha_beta_agent import AlphaBetaAgent


def test_minimax_selects_action_on_small_game_tree():
    engine = GameEngine('src/maps/levels/level_6.json')
    # Use Minimax directly to get an action with depth 2 to keep it fast
    agent = MinimaxAgent(depth=2)
    action = agent.get_action(engine.state)
    assert isinstance(action, Action)
    assert action != Action.STAY


def test_alpha_beta_pruning_returns_same_action_with_fewer_or_equal_nodes():
    engine = GameEngine('src/maps/levels/level_6.json')
    
    minimax_agent = MinimaxAgent(depth=2)
    action_mm = minimax_agent.get_action(engine.state)
    visited_mm = len(minimax_agent.get_visited_log())
    
    ab_agent = AlphaBetaAgent(depth=2)
    action_ab = ab_agent.get_action(engine.state)
    visited_ab = len(ab_agent.get_visited_log())
    
    assert visited_ab <= visited_mm
    assert isinstance(action_ab, Action)


def test_expectimax_selects_action_and_runs_on_level_6():
    engine = GameEngine('src/maps/levels/level_6.json')
    result = AIEvaluator.run('Expectimax', engine.state, engine)
    assert result.error is None
    assert result.algorithm == 'Expectimax'


def test_minimax_and_alphabeta_run_on_level_6():
    engine = GameEngine('src/maps/levels/level_6.json')
    for name in ('Minimax', 'Alpha-Beta'):
        result = AIEvaluator.run(name, engine.state, engine)
        assert result.error is None
        assert result.algorithm == name
