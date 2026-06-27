import os
from PIL import Image

tiles_dir = r"d:\Tom_and_Jerry\GameAI\assets\tiles"
for filename in os.listdir(tiles_dir):
    if filename.endswith('.png'):
        filepath = os.path.join(tiles_dir, filename)
        img = Image.open(filepath)
        bbox = img.getbbox()
        print(f"{filename}: size={img.size}, bbox={bbox}")
