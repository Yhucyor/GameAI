import pygame
from dataclasses import replace

from core.action import Action
from core.app_controller import AppController
from core.game_engine import GameEngine


def test_fire_damages_once_on_entry_without_stunning_jerry():
    engine = GameEngine('src/maps/levels/level_1.json')
    engine.state = replace(engine.state, jerry_pos=(6, 7))

    on_fire = engine.step(Action.RIGHT)
    escaped = engine.step(Action.LEFT)
    entered_again = engine.step(Action.RIGHT)

    assert on_fire.jerry_pos == (6, 8)
    assert on_fire.jerry_hp == 2
    assert on_fire.jerry_stunned_turns == 0
    assert escaped.jerry_pos == (6, 7)
    assert escaped.jerry_hp == 2
    assert entered_again.jerry_hp == 1
    assert entered_again.jerry_stunned_turns == 0


def test_arrow_keys_are_the_only_level_four_controls_needed():
    assert AppController.action_for_key(pygame.K_UP) == Action.UP
    assert AppController.action_for_key(pygame.K_DOWN) == Action.DOWN
    assert AppController.action_for_key(pygame.K_LEFT) == Action.LEFT
    assert AppController.action_for_key(pygame.K_RIGHT) == Action.RIGHT
    assert AppController.action_for_key(pygame.K_SPACE) == Action.STAY


def test_level_four_up_jumps_and_down_fast_falls():
    engine = GameEngine('src/maps/levels/level_4.json')
    start_row = engine.state.jerry_pos[0]
    jumped = engine.step(Action.UP)
    assert jumped.jerry_pos[0] < start_row
    assert jumped.jerry_velocity_y < 0

    engine.load_level('src/maps/levels/level_4.json')
    engine.state = replace(
        engine.state,
        jerry_pos=(5, 5),
        jerry_velocity_y=0,
    )
    fallen = engine.step(Action.DOWN)
    assert fallen.jerry_pos[0] > 5
    assert fallen.jerry_velocity_y > 0


def test_level_four_is_winnable_with_arrow_actions():
    engine = GameEngine('src/maps/levels/level_4.json', enable_wind=False)
    actions = [
        Action.UP,
        Action.RIGHT,
        Action.DOWN,
        Action.UP,
        Action.RIGHT,
        Action.RIGHT,
        Action.RIGHT,
        Action.UP,
        Action.RIGHT,
        Action.RIGHT,
        Action.RIGHT,
        Action.UP,
        Action.RIGHT,
        Action.RIGHT,
        Action.RIGHT,
    ]

    for action in actions:
        engine.step(action)

    assert engine.state.is_win()
    assert not engine.state.is_lose()
