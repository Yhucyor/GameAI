from dataclasses import replace

from core.action import Action
from core.app_controller import AppController
from core.game_engine import GameEngine


def test_scroll_moves_every_visible_gameplay_coordinate_together():
    engine = GameEngine('src/maps/levels/level_3.json')
    initial = engine.state
    initial_door = engine.door_pos

    state = engine.step(Action.STAY, apply_scroll=True)

    assert state.jerry_pos == (initial.jerry_pos[0] + 1, initial.jerry_pos[1])
    assert state.cheese_pos == (initial.cheese_pos[0] + 1, initial.cheese_pos[1])
    assert engine.door_pos == (initial_door[0] + 1, initial_door[1])
    assert state.scroll_offset_y == 1
    assert all(0 <= row < state.grid_size for row, _ in state.walls)
    assert all(0 <= row < state.grid_size for row, _ in state.costs)


def test_falling_outside_viewport_creates_stable_terminal_state():
    engine = GameEngine('src/maps/levels/level_3.json')

    for _ in range(100):
        engine.step(Action.STAY, apply_scroll=True)

    state = engine.state
    assert state.is_lose()
    assert state.loss_reason == 'fell_outside_viewport'
    assert state.jerry_hp == 0
    assert 0 <= state.jerry_pos[0] < state.grid_size
    assert state.turn == 5


def test_reaching_cheese_stops_scroll_and_wins():
    engine = GameEngine('src/maps/levels/level_3.json')
    engine.state = replace(
        engine.state,
        jerry_pos=(1, 7),
        cheese_pos=(0, 7),
        walls=frozenset(),
        costs={},
    )

    state = engine.step(Action.UP)

    assert state.is_win()
    assert not state.is_lose()
    assert state.jerry_pos == state.cheese_pos == (0, 7)
    assert state.scroll_offset_y == 0


def test_manual_movement_does_not_trigger_an_extra_scroll():
    engine = GameEngine('src/maps/levels/level_3.json')
    initial = engine.state

    state = engine.step(Action.LEFT)

    assert state.scroll_offset_y == initial.scroll_offset_y
    assert state.cheese_pos == initial.cheese_pos
    assert state.jerry_pos[0] == initial.jerry_pos[0]


def test_level_three_has_a_playable_winning_sequence():
    engine = GameEngine('src/maps/levels/level_3.json')
    actions = [
        Action.LEFT,
        *([Action.UP] * 10),
        Action.RIGHT,
    ]

    for action in actions:
        engine.step(action, apply_scroll=True)

    assert engine.state.is_win()
    assert not engine.state.is_lose()

def _make_level_three_auto_controller(algo_name):
    controller = AppController.__new__(AppController)
    controller.engine = GameEngine('src/maps/levels/level_3.json')
    controller.selected_level = 3
    controller.selected_algo_name = algo_name
    controller.level_algos = {3: ['Hill Climbing', 'Simulated Annealing', 'Local Beam Search']}
    controller.renderer = None
    controller.ai_path = None
    controller.auto_follow_enabled = True
    controller.auto_follow_index = 0
    controller.ai_anim = None
    return controller


def test_level_three_local_search_auto_follow_uses_algorithm_step():
    for algo_name in ('Hill Climbing', 'Simulated Annealing', 'Local Beam Search'):
        controller = _make_level_three_auto_controller(algo_name)

        for _ in range(30):
            controller._trigger_ai_search_with_anim(instant=True)
            assert controller.ai_path and len(controller.ai_path) >= 2, algo_name

            current = controller.engine.state.jerry_pos
            target = controller.ai_path[1]
            action = controller._action_toward(current, target)
            assert action != Action.STAY, algo_name

            state = controller.engine.step(action, apply_scroll=True)
            if state.is_win() or state.is_lose():
                break
            assert state.jerry_pos == (target[0] + 1, target[1]), algo_name

        assert controller.engine.state.turn > 0, algo_name
