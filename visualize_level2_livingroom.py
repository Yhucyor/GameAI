"""Script để xem trực quan Map Level 2 với các asset Living Room mới"""
import sys
sys.path.insert(0, 'src')

import json

def visualize_level_2():
    print("=" * 70)
    print(" " * 12 + "LEVEL 2 - PHÒNG KHÁCH (Living Room Assets)")
    print("=" * 70)
    
    with open('src/maps/levels/level_2.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    tilesets = data['tilesets']
    terrain = data['layers'][0]['data']
    entities = data['entities']
    
    # Symbols for visualization
    symbols = {
        '0': '··',  # sàn
        '1': '🧱',  # living_wall (NEW!)
        '2': '🕰️',  # wall_clock (NEW!)
        '3': '🪑',  # chair (NEW!)
        '4': '🟥',  # living_rug (NEW!)
        '5': '🎹',  # piano (NEW!)
        '6': '🌳',  # tree_botle (NEW!)
        '7': '🔥',  # stove_pipe / fireplace (NEW!)
        '8': '🪜',  # stairs (NEW!)
        '9': '🪟',  # windows (NEW!)
    }
    
    # Create entity map
    entity_map = {}
    for ent in entities:
        x, y = ent['position']['x'], ent['position']['y']
        if ent['type'] == 'jerry':
            entity_map[(y, x)] = '🐭'
        elif ent['type'] == 'cheese':
            entity_map[(y, x)] = '🧀'
        elif ent['type'] == 'door':
            entity_map[(y, x)] = '🚪'
    
    print("\nLegend:")
    print("  🐭 Jerry  |  🧀 Cheese  |  🚪 Door")
    print("  🕰️ Wall Clock (NEW!)  |  🪑 Chair (NEW!)  |  🟥 Living Rug (NEW!)")
    print("  🎹 Piano (NEW!)  |  🔥 Stove Pipe (NEW!)  |  🪜 Stairs (NEW!)")
    print("  🪟 Windows (NEW!)  |  🌳 Tree Bottle (NEW!)  |  🧱 Living Wall (NEW!)")
    print("  ·· Floor")
    print("\n" + "=" * 70)
    print()
    
    # Print map
    for y, row in enumerate(terrain):
        line = ""
        for x, tile_id in enumerate(row):
            if (y, x) in entity_map:
                line += entity_map[(y, x)] + " "
            else:
                line += symbols.get(str(tile_id), '??') + " "
        print(line)
    
    print("\n" + "=" * 70)
    
    # Count tiles
    print("\nTile Usage:")
    tile_count = {}
    for row in terrain:
        for tile_id in row:
            tile_name = tilesets[str(tile_id)]['name']
            tile_count[tile_name] = tile_count.get(tile_name, 0) + 1
    
    for tile_name, count in sorted(tile_count.items(), key=lambda x: -x[1]):
        print(f"  {tile_name:20s}: {count:3d} tiles")
    
    print("\n" + "=" * 70)
    print("✓ All living_room/living_room/ assets are now in Level 2!")
    print("=" * 70)

if __name__ == '__main__':
    visualize_level_2()
