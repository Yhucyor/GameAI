from dataclasses import replace

from core.action import Action
from core.game_engine import GameEngine
from core.game_state import GameState


def make_state(**overrides):
    values = {
        'jerry_pos': (1, 1),
        'jerry_hp': 3,
        'jerry_max_hp': 3,
        'jerry_stunned_turns': 0,
        'enemies': (),
        'walls': frozenset(),
        'cheese_pos': (2, 2),
        'grid_size': 3,
        'costs': {(1, 1): 1.0},
    }
    values.update(overrides)
    return GameState(**values)


def test_state_is_hashable_even_with_cost_mapping():
    state = make_state()
    assert isinstance(hash(state), int)


def test_cheese_and_defeated_boss_are_win_conditions():
    assert make_state(jerry_pos=(2, 2)).is_win()
    boss = (('boss', 'vacuum_boss', (0, 0), 0),)
    assert make_state(enemies=boss).is_win()


def test_zero_hp_or_outside_grid_are_loss_conditions():
    assert make_state(jerry_hp=0).is_lose()
    assert make_state(jerry_pos=(-1, 1)).is_lose()
    assert not make_state(jerry_stunned_turns=2).is_lose()


def test_engine_stops_after_terminal_state():
    engine = GameEngine('src/maps/levels/level_1.json')
    terminal = replace(engine.state, jerry_hp=0)
    engine.state = terminal

    returned = engine.step(Action.RIGHT)

    assert returned is terminal
    assert engine.state is terminal
    assert engine.game_over


def test_stun_consumes_a_turn_without_reviving_zero_hp():
    engine = GameEngine('src/maps/levels/level_1.json')
    start = engine.state.jerry_pos
    engine.state = replace(engine.state, jerry_stunned_turns=2)

    state = engine.step(Action.RIGHT)

    assert state.jerry_pos == start
    assert state.jerry_stunned_turns == 1
    assert state.turn == 1


def test_loading_level_restarts_terminal_state():
    engine = GameEngine('src/maps/levels/level_1.json')
    engine.state = replace(engine.state, jerry_hp=0)
    engine.game_over = True

    engine.load_level('src/maps/levels/level_1.json')

    assert engine.state.jerry_hp == engine.state.jerry_max_hp
    assert engine.state.turn == 0
    assert not engine.game_over


def test_door_transition_loads_target_level():
    engine = GameEngine('src/maps/levels/level_1.json')
    engine.state = replace(engine.state, jerry_pos=engine.door_pos)

    assert engine.check_level_transition()
    assert engine.game_map.info['id'] == 'level_2'
    assert engine.state.turn == 0


def test_level_five_patrol_path_is_loaded_from_zone_type():
    engine = GameEngine('src/maps/levels/level_5.json')
    assert engine.spike_patrol_path
    assert engine.spike_patrol_path[0] == (7, 7)
