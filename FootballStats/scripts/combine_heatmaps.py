"""Combine Raphinha's season heatmaps into a single titled image."""
from PIL import Image, ImageDraw, ImageFont
import os

charts_dir = "/Users/ahmedal-kinani/Desktop/FootballStats/charts"
seasons = ["22-23", "23-24", "24-25", "25-26", "26-27"]
season_labels = ["2022/2023", "2023/2024", "2024/2025", "2025/2026", "2026/2027"]

images = []
for s in seasons:
    img = Image.open(os.path.join(charts_dir, f"Raphinha{s}.jpg"))
    images.append(img)

cols = 3
rows = 2
title_height = 70
padding = 20

max_w = max(img.width for img in images)
max_h = max(img.height for img in images)

cell_w = max_w + padding
cell_h = max_h + title_height + padding

total_w = cols * cell_w + padding
total_h = rows * cell_h + padding

combined = Image.new("RGB", (total_w, total_h), color=(255, 255, 255))
draw = ImageDraw.Draw(combined)

try:
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 40)
except Exception:
    font = ImageFont.load_default()

for idx, (img, label) in enumerate(zip(images, season_labels)):
    r = idx // cols
    c = idx % cols
    x = padding + c * cell_w
    y = padding + r * cell_h
    title = f"Raphinha La Liga Heatmap ({label})"
    draw.text((x + max_w // 2, y), title, fill=(0, 0, 0), font=font, anchor="mt")
    img_x = x + (max_w - img.width) // 2
    img_y = y + title_height
    combined.paste(img, (img_x, img_y))

out_path = os.path.join(charts_dir, "Raphinha_heatmaps_combined.png")
combined.save(out_path)
print(f"Saved: {out_path}")
print(f"Size: {combined.size}")
