"""Erzeugt das Vorschaubild für Link-Vorschauen (Open Graph, 1200x630) aus dem Logo: python3 tools_ogbild.py"""
from PIL import Image

logo = Image.open("assets/img/logo.jpg").convert("RGB")
hintergrund = logo.getpixel((3, 3))          # Außenfarbe des Logos, damit die Seitenränder nahtlos ansetzen
bild = Image.new("RGB", (1200, 630), hintergrund)
bild.paste(logo.resize((630, 630), Image.LANCZOS), (285, 0))
bild.save("assets/img/og-image.jpg", quality=88, optimize=True, progressive=True)
print("assets/img/og-image.jpg", bild.size)
