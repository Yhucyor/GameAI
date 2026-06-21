import json
from pathlib import Path

import pytest

from maps.map_loader import GameMap, MapValidationError


MAP_DIR = Path(__file__).resolve().parents[2] / 'src' / 'maps'


def _minimal_map():
    return {
        'map_info': {
            'id': 'test',
            'name': 'Test map',
            'width': 2,
            'height': 2,
            'ai_category': 'test',
        },
        'tilesets': {
            '0': {'name': 'floor', 'walkable': True, 'cost': 1.0},
        },
        'layers': [
            {'name': 'terrain', 'data': [[0, 0], [0, 0]]},
        ],
        'entities': [
            {'id': 'jerry', 'type': 'jerry', 'position': {'x': 0, 'y': 0}},
            {'id': 'cheese', 'type': 'cheese', 'position': {'x': 1, 'y': 1}},
        ],
        'zones': [],
        'environment_params': {},
    }


def test_all_project_maps_match_schema():
    maps = sorted(MAP_DIR.glob('level_*.json'))
    assert len(maps) == 6
    for path in maps:
        game_map = GameMap(path)
        assert len(game_map.grid) == game_map.height
        assert all(len(row) == game_map.width for row in game_map.grid)


def test_invalid_terrain_height_reports_file_and_field(tmp_path):
    data = _minimal_map()
    data['layers'][0]['data'].pop()
    path = tmp_path / 'bad_height.json'
    path.write_text(json.dumps(data), encoding='utf-8')

    with pytest.raises(MapValidationError) as exc_info:
        GameMap(path)

    message = str(exc_info.value)
    assert 'bad_height.json' in message
    assert 'layers.terrain.data' in message
    assert 'map_info.height' in message


def test_out_of_bounds_entity_is_rejected(tmp_path):
    data = _minimal_map()
    data['entities'][0]['position'] = {'x': 2, 'y': 0}
    path = tmp_path / 'bad_entity.json'
    path.write_text(json.dumps(data), encoding='utf-8')

    with pytest.raises(MapValidationError, match='nằm ngoài bản đồ'):
        GameMap(path)
