import os
from PIL import Image

tiles_dir = r"d:\Tom_and_Jerry\GameAI\assets\tiles"
output_path = r"d:\Tom_and_Jerry\GameAI\scratch\images_info.txt"

with open(output_path, "w", encoding="utf-8") as out:
    out.write("Image files in assets/tiles:\n")
    for filename in sorted(os.listdir(tiles_dir)):
        if filename.endswith('.png'):
            filepath = os.path.join(tiles_dir, filename)
            try:
                img = Image.open(filepath)
                bbox = img.getbbox()
                out.write(f"{filename}: size={img.size}, bbox={bbox}, mode={img.mode}\n")
            except Exception as e:
                out.write(f"Error reading {filename}: {e}\n")
print("Done")
