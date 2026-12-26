"""Combine Messi_first17.png and Messi_remaining20.png side by side.

Outputs charts/Messi_goal_tally_combined.png.
"""
from PIL import Image
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
CHARTS = BASE / 'charts'

img1 = Image.open('/Users/ahmedal-kinani/Desktop/lectures2/Messi_first17.png').convert('RGB')
img2 = Image.open('/Users/ahmedal-kinani/Desktop/lectures2/Messi_remaining20.png').convert('RGB')

# Scale both to the same height (use the smaller height to avoid upscaling)
target_height = min(img1.height, img2.height)
w1 = int(img1.width * target_height / img1.height)
w2 = int(img2.width * target_height / img2.height)
img1 = img1.resize((w1, target_height), Image.LANCZOS)
img2 = img2.resize((w2, target_height), Image.LANCZOS)

gap = 40
canvas = Image.new('RGB', (w1 + gap + w2, target_height), 'white')
canvas.paste(img1, (0, 0))
canvas.paste(img2, (w1 + gap, 0))

out = CHARTS / 'Messi_goal_tally_combined.png'
canvas.save(out, dpi=(300, 300))
print(f'Saved {out} ({canvas.size[0]}x{canvas.size[1]})')
