"""Lädt die Kandidatenbilder der Kommunalwahl 2025 von der alten Seite fwg-oelde.de herunter.

Aufruf:  python3 tools_kandidatenfotos.py            (nur herunterladen)
         python3 tools_kandidatenfotos.py --zuordnen (zusätzlich "photo" in candidates.json setzen)

Die Dateien landen in assets/img/kandidaten/ und heißen nach Wahlbezirk und Name,
z. B. wb15-jannik-desel.jpg. Die Zuordnung steht auch in kandidatenfotos.csv.
Nutzungsrechte vor dem Livegang klären (Dateinamen "OeldeToVote" deuten auf eine Fotoaktion hin).
"""
import csv
import json
import sys
import urllib.request
from pathlib import Path

BASE = "https://fwg-oelde.de/wp-content/uploads/2025/08/"
ZIEL = Path("assets/img/kandidaten")

# Wahlbezirk, Name, Datei auf der alten Seite (Mediathek, August 2025)
FOTOS = [
    (1, "Hubert Bleß", "OeldeToVote_WB_1_HUbertB_Bless.jpg"),
    (2, "Marc Hunkenschröder", "OeldeToVote_WB_2_Marc_Hunkenschroeder.jpg"),
    (3, "Ralf Niebusch", "OeldeToVote_WB_3_Ralf_Niebusch.jpg"),
    (4, "Alexander Fertich", "OeldeToVote_WB_4_Alexander_Fertich.jpg"),
    (5, "Friedhelm Hoberg", "OeldeToVote_WB_5_Friedhelm_Hoberg.jpg"),
    (6, "Berthold Sindermann", "OeldeToVote_WB_6_Berthold_Sindermann.jpg"),
    (7, "Ludger Lücke", "OeldeToVote_WB_7_Ludger_Luecke.jpg"),
    (8, "Andreas Sumkötter", "OeldeToVote_WB_8_Andreas_Sumkoetter.jpg"),
    (9, "Manuela Steuer", "OeldeToVote_WB_9_Manuela_Steuer.jpg"),
    (10, "Wolf-Rüdiger Soldat", "OeldeToVote_WB_10_Wolf-Ruediger_Soldat.jpg"),
    (11, "Rolf Pickenäcker", "OeldeToVote_WB_11_Rolf_Pickenaecker.jpg"),
    (12, "Thorsten Fibbe", "OeldeToVote_WB_12_Thorsten_Fibbe.jpg"),
    (13, "Achim Hakenholt", "OeldeToVote_WB_13_Achim_Hakenholt.jpg"),
    (14, "Thomas Populoh", "OeldeToVote_WB_14_Thomas_Populoh.jpg"),
    (15, "Jannik Desel", "OeldeToVote_WB_15_Jannik_Desel.jpg"),
    (16, "Thorsten Retzlaff", "OeldeToVote_WB_16_Thorsten_Retzlaff.jpg"),
    # WB 17: auf der alten Seite nur ein Bild "Mit uns", kein Porträt von Sebastian Windhövel
    (17, "Sebastian Windhövel", "OeldeToVote_WB_17_Mit_uns.jpg"),
    (18, "Felix Knop", "OeldeToVote_WB_18_Felix_Knop.jpg"),
    (19, "Bernhard Poppenberg", "OeldeToVote_WB_19_Bernhard_Poppenberg.jpg"),
]
KEIN_PORTRAET = {17}


def slug(name):
    s = name.lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss"), (" ", "-")):
        s = s.replace(a, b)
    return s


def dateiname(wb, name):
    return f"wb{wb:02d}-{slug(name)}.jpg"


def main():
    ZIEL.mkdir(parents=True, exist_ok=True)
    zeilen, fehler = [], []
    for wb, name, quelle in FOTOS:
        ziel = ZIEL / dateiname(wb, name)
        url = BASE + quelle
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "FWG-Website-Umzug"})
            with urllib.request.urlopen(req, timeout=30) as r:
                ziel.write_bytes(r.read())
            print(f"ok   WB {wb:>2}  {name:<22} -> {ziel}")
        except Exception as e:  # noqa: BLE001
            fehler.append(name)
            print(f"FEHLER WB {wb:>2} {name}: {e}")
        zeilen.append({"wahlbezirk": wb, "name": name, "datei": str(ziel), "quelle": url,
                       "hinweis": "kein Porträt (Bild 'Mit uns')" if wb in KEIN_PORTRAET else ""})

    with open("kandidatenfotos.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(zeilen[0]))
        w.writeheader()
        w.writerows(zeilen)

    if "--zuordnen" in sys.argv:
        data = json.load(open("candidates.json", encoding="utf-8"))
        for c in data["kandidaten"]:
            wb = int(c["wahlbezirk"])
            pfad = ZIEL / dateiname(wb, c["name"])
            if wb not in KEIN_PORTRAET and pfad.exists():
                c["photo"] = pfad.as_posix()
        json.dump(data, open("candidates.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print("candidates.json aktualisiert, danach: python3 build.py")

    print(f"\n{len(FOTOS) - len(fehler)} von {len(FOTOS)} Bildern gespeichert.")
    if fehler:
        sys.exit(1)


if __name__ == "__main__":
    main()
