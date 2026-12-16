"""Schneidet Porträts für Team- und Kandidatenseite aus den Kandidatenbildern: python3 tools_teamfotos.py"""
from pathlib import Path
import cv2
import numpy as np

# id: (Datei, Gesichtsmitte x, Haaransatz y) im Bild 1920x1080
FOTOS = {
    "bless": ("wb01-hubert-bless", 602, 147), "fertich": ("wb04-alexander-fertich", 553, 157),
    "hoberg": ("wb05-friedhelm-hoberg", 570, 136), "luecke": ("wb07-ludger-luecke", 602, 140),
    "steuer": ("wb09-manuela-steuer", 630, 98), "soldat": ("wb10-wolf-ruediger-soldat", 581, 164),
    "pickenaecker": ("wb11-rolf-pickenaecker", 570, 175), "fibbe": ("wb12-thorsten-fibbe", 595, 164),
    "hakenholt": ("wb13-achim-hakenholt", 588, 105), "populoh": ("wb14-thomas-populoh", 588, 112),
    "jdesel": ("wb15-jannik-desel", 542, 130), "retzlaff": ("wb16-thorsten-retzlaff", 595, 182),
    "knop": ("wb18-felix-knop", 577, 182), "poppenberg": ("wb19-bernhard-poppenberg", 612, 161),
    "niebusch": ("wb03-ralf-niebusch", 535, 172),  # nur Kandidatenseite (kein Teammitglied)
}
UNTEN = {"niebusch": 660}  # unterer Rand des Ausschnitts, Standard 672 (darunter beginnt das orange Haken-Logo der Kachel)
BREIT = {"fibbe", "hakenholt", "populoh", "soldat", "pickenaecker"}  # zweistellige Wahlbezirke
ZIEL = Path("assets/img/team/foto")
ZIEL.mkdir(parents=True, exist_ok=True)

for pid, (datei, cx, haar) in FOTOS.items():
    im = cv2.imread(f"assets/img/kandidaten/{datei}.jpg")
    # Orangen Schriftzug "WB n" im Hintergrund entfernen, die Person bleibt unverändert
    x0, x1 = (700, 925) if pid == "jdesel" else (225, 500 if pid in BREIT else 450)
    b, g, r = (im[70:185, x0:x1, c].astype(int) for c in range(3))
    treffer = ((r > 190) & (r - g > 55) & (r - b > 70)).astype("uint8") * 255
    maske = np.zeros(im.shape[:2], "uint8")
    maske[70:185, x0:x1] = cv2.dilate(treffer, np.ones((9, 9), "uint8"))
    im = cv2.inpaint(im, maske, 7, cv2.INPAINT_TELEA)
    oben, unten = max(20, haar - 58), UNTEN.get(pid, 672)
    breite = int((unten - oben) * 220 / 260)
    links = min(max(155, cx - breite // 2), 955 - breite)
    bild = cv2.resize(im[oben:unten, links:links + breite], (440, 520), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(ZIEL / f"{pid}.jpg"), bild, [cv2.IMWRITE_JPEG_QUALITY, 84])
print(len(FOTOS), "Fotos")
