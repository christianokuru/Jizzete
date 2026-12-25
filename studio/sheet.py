"""Contact sheet for reviewing renders: python sheet.py <out.png> <render.png>..."""
import sys

from PIL import Image

images = [Image.open(path).convert("RGB") for path in sys.argv[2:]]
height = 600
images = [image.resize((round(image.width * height / image.height), height)) for image in images]
sheet = Image.new("RGB", (sum(image.width for image in images), height))
left = 0
for image in images:
    sheet.paste(image, (left, 0))
    left += image.width
sheet.save(sys.argv[1])
