"""Test script để kiểm tra Map Level 2 với các asset Living Room mới"""
import sys
sys.path.insert(0, 'src')

from maps.map_loader import GameMap

def test_level_2():
    print("=" * 60)
    print("Testing Level 2 - Living Room with New Assets")
    print("=" * 60)
    
    # Load map
    map_path = 'src/maps/levels/level_2.json'
    game_map = GameMap(map_path)
    
    print(f"\n✓ Map loaded successfully!")
    print(f"  Name: {game_map.info['name']}")
    print(f"  Size: {game_map.width}x{game_map.height}")
    print(f"  Description: {game_map.info['description']}")
    
    # Load raw JSON to check tilesets
    import json
    with open(map_path, 'r', encoding='utf-8') as f:
        raw_data = json.load(f)
    
    # Check tilesets
    tilesets = raw_data.get('tilesets', {})
    print(f"\n✓ Tilesets ({len(tilesets)} types):")
    for tile_id, tile_info in sorted(tilesets.items(), key=lambda x: int(x[0])):
        walkable = "✓" if tile_info['walkable'] else "✗"
        print(f"  [{tile_id}] {tile_info['name']:20s} - Walkable: {walkable}, Cost: {tile_info['cost']}")
    
    # Check entities
    entities = raw_data.get('entities', [])
    print(f"\n✓ Entities ({len(entities)}):")
    for entity in entities:
        pos = entity['position']
        print(f"  - {entity['type']:10s} at ({pos['x']}, {pos['y']})")
    
    # Check new assets
    print(f"\n✓ New Living Room Assets:")
    new_assets = ['cabinet', 'sofa', 'rug']
    for asset in new_assets:
        found = any(t['name'] == asset for t in tilesets.values())
        status = "✓ Found" if found else "✗ Not found"
        print(f"  {asset:15s}: {status}")
    
    print("\n" + "=" * 60)
    print("Test completed successfully! 🎉")
    print("=" * 60)

if __name__ == '__main__':
    test_level_2()
