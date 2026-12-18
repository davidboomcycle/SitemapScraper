from PIL import Image
import os

img_path = r"C:/Users/david/.gemini/antigravity/brain/8fa957d4-130b-4c8e-9216-cd1a7b347622/app_icon_v2_1764961930154.png"
output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scraper_icon.ico")

try:
    img = Image.open(img_path)
    # Resize to standard icon sizes if needed, but saving as ICO usually handles it.
    # We'll save with multiple sizes for best quality
    img.save(output_path, format='ICO', sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    print(f"Successfully converted to {output_path}")
except Exception as e:
    print(f"Error: {e}")
