#!/usr/bin/env python3
# Zieht die neue Versandstaffel durch alle Seitentexte nach.
import re, pathlib, collections

WURZEL = pathlib.Path("/home/claude/deploy")

# Reihenfolge zaehlt: der laengste Satz zuerst, sonst zerlegt eine
# kuerzere Regel ihn und die lange greift nicht mehr.
ERSATZ = [
    ("DHL GoGreen, versichert. 4,90 € innerhalb Deutschlands, ab 59 € Warenwert "
     "kostenfrei. Österreich 8,90 €, Schweiz 14,90 € zzgl. Einfuhrabgaben.",
     "DHL GoGreen, versichert. 14,95 € je Paket bis 10 kg. Ab 199 € Warenwert "
     "und bis 10 kg Gewicht versandfrei. Schweiz zzgl. Einfuhrabgaben."),
    ("Versandkostenfrei ab 59 € · Lieferung in 1–2 Werktagen",
     "Ab 199 € versandfrei (bis 10 kg) · Lieferung in 1–2 Werktagen"),
    ("Lieferzeit 1–2 Werktage · Versandkostenfrei ab 59 €",
     "Lieferzeit 1–2 Werktage · Ab 199 € versandfrei (bis 10 kg)"),
    ("versandkostenfrei ab 59 €", "ab 199 € versandfrei"),
    ("Versandkostenfrei ab 59 €", "Ab 199 € versandfrei (bis 10 kg)"),
]

zaehler = collections.Counter()
for datei in sorted(WURZEL.glob("*.html")):
    q = datei.read_text(encoding="utf-8")
    vorher = q
    for alt, neu in ERSATZ:
        n = q.count(alt)
        if n:
            q = q.replace(alt, neu)
            zaehler[alt[:40]] += n
    if q != vorher:
        datei.write_text(q, encoding="utf-8")

for k, v in zaehler.items():
    print(f"{v:3}×  {k}…")

# Was bleibt stehen?
rest = []
for datei in sorted(WURZEL.glob("*.html")):
    for treffer in re.findall(r"[^<>]{0,60}(?:ab 59 ?€|4,90 ?€|8,90 ?€|14,90 ?€)[^<>]{0,30}",
                              datei.read_text(encoding="utf-8")):
        rest.append((datei.name, treffer.strip()))
if rest:
    print("\nNoch offen:")
    for d, t in rest[:20]:
        print(" ", d, "|", t)
else:
    print("\nKeine alten Versandangaben mehr in den Seiten.")
