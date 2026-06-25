"""Script để xem trực quan Map Level 1 với các asset Kitchen"""
import sys
sys.path.insert(0, 'src')

import json

def visualize_level_1():
    print("=" * 70)
    print(" " * 20 + "LEVEL 1 - NHÀ BẾP")
    print("=" * 70)
    
    with open('src/maps/levels/level_1.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    tilesets = data['tilesets']
    terrain = data['layers'][0]['data']
    entities = data['entities']
    
    # Symbols for visualization
    symbols = {
        '0': '··',  # sàn
        '1': '██',  # tường
        '2': '🍽️',  # dining table (NEW!)
        '3': '🗄️',  # kitchen cabinet (NEW!)
        '4': '🌿',  # fern plant (NEW!)
        '5': '🔥',  # stove (NEW!)
        '6': '🚰',  # island sink (NEW!)
        '7': '📺',  # appliances (NEW!)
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
    print("  🍽️ Dining Table (NEW!)  |  🗄️ Kitchen Cabinet (NEW!)")
    print("  🌿 Fern Plant (NEW!)  |  🔥 Stove (NEW!)")
    print("  🚰 Island Sink (NEW!)  |  📺 Appliances (NEW!)")
    print("  ██ Wall  |  ·· Floor")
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
    print("✓ Kitchen assets from Chicken_Room are now in Level 1!")
    print("=" * 70)

if __name__ == '__main__':
    visualize_level_1()
