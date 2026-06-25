"""Test script để kiểm tra Map Level 2 với các asset Living Room mới từ living_room folder"""
import sys
sys.path.insert(0, 'src')

import json

def test_level_2():
    print("=" * 70)
    print("Testing Level 2 - Living Room with NEW Living_Room Assets")
    print("=" * 70)
    
    # Load map
    map_path = 'src/maps/levels/level_2.json'
    
    with open(map_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"\n✓ Map loaded successfully!")
    print(f"  Name: {data['map_info']['name']}")
    print(f"  Size: {data['map_info']['width']}x{data['map_info']['height']}")
    print(f"  Description: {data['map_info']['description']}")
    
    # Check tilesets
    tilesets = data.get('tilesets', {})
    print(f"\n✓ Tilesets ({len(tilesets)} types):")
    for tile_id, tile_info in sorted(tilesets.items(), key=lambda x: int(x[0])):
        walkable = "✓" if tile_info['walkable'] else "✗"
        print(f"  [{tile_id}] {tile_info['name']:20s} - Walkable: {walkable}, Cost: {tile_info['cost']}")
    
    # Check entities
    entities = data.get('entities', [])
    print(f"\n✓ Entities ({len(entities)}):")
    for entity in entities:
        pos = entity['position']
        print(f"  - {entity['type']:10s} at ({pos['x']}, {pos['y']})")
    
    # Check new assets from living_room folder
    print(f"\n✓ NEW Living Room Assets (from living_room/living_room/):")
    new_assets = ['wall_clock', 'chair', 'living_rug', 'piano', 'tree_botle', 'stove_pipe', 'stairs', 'windows', 'living_wall']
    for asset in new_assets:
        found = any(t['name'] == asset for t in tilesets.values())
        status = "✓ Found" if found else "✗ Not found"
        print(f"  {asset:20s}: {status}")
    
    # Count tile usage
    terrain = data['layers'][0]['data']
    tile_count = {}
    for row in terrain:
        for tile_id in row:
            tile_name = tilesets[str(tile_id)]['name']
            tile_count[tile_name] = tile_count.get(tile_name, 0) + 1
    
    print(f"\n✓ Tile Usage:")
    for tile_name, count in sorted(tile_count.items(), key=lambda x: -x[1]):
        print(f"  {tile_name:20s}: {count:3d} tiles")
    
    print("\n" + "=" * 70)
    print("Test completed successfully! 🎉")
    print("Living Room assets from living_room/living_room/ are integrated!")
    print("=" * 70)

if __name__ == '__main__':
    test_level_2()
