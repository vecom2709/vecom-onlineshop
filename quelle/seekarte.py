#!/usr/bin/env python3
"""Baut die Erzeugerkarte in eine Portolankarte um.

Die Geometrie bleibt, wie sie ist — sie stammt aus amtlichen Geodaten
und das ist das Beste an der Karte. Ausgetauscht wird nur die Huelle:
Pergament, Windrosen, Kompassrose, Kartusche, Massstab.
"""
import re, math, pathlib, sys

WURZEL = pathlib.Path("/home/claude/deploy")
BREITE, HOEHE = 900, 747

# ---- Geometrie aus der gesicherten Quelle --------------------------
# Nicht aus den Seiten lesen: beim zweiten Lauf staende dort schon das
# eigene Ergebnis, und die Kueste ginge verloren.
import json
daten = json.loads((WURZEL / "quelle" / "kueste.json").read_text(encoding="utf-8"))
flaechen = daten["flaechen"]
kueste_gross, kueste_klein = daten["kueste_gross"], daten["kueste_klein"]
orte = [(o["href"], o["titel"], o["x"], o["y"]) for o in daten["orte"]]
if len(flaechen) != 2 or len(orte) != 12:
    sys.exit(f"Quelle unvollstaendig: {len(flaechen)} Flaechen, {len(orte)} Orte")

# ---- Windrosen: Knoten auf einem Kreis, jeder mit 32 Strahlen ------
MX, MY, R = 452, 374, 330          # Hauptknoten und Radius des Netzes
def knoten():
    """Mittelknoten plus sechzehn auf dem Kreis — wie auf den alten
       Portolankarten, wo jeder Knoten das Netz weitertraegt."""
    p = [(MX, MY)]
    for i in range(8):
        w = math.radians(i * 45)
        p.append((MX + R * math.sin(w), MY - R * math.cos(w)))
    return p

def strahlen(px, py, laenge=1400):
    d = []
    for i in range(32):
        w = math.radians(i * 11.25)
        d.append(f"M{px:.1f},{py:.1f}L{px + laenge * math.sin(w):.1f},{py - laenge * math.cos(w):.1f}")
    return "".join(d)

netz_fein = "".join(strahlen(x, y) for x, y in knoten()[1:])
netz_haupt = strahlen(MX, MY)

# ---- Kompassrose ----------------------------------------------------
def rose(cx, cy, r):
    t = []
    # Acht Hauptspitzen, abwechselnd hell und dunkel — die Kante
    # zwischen beiden Haelften gibt der Rose ihre Plastik.
    for i in range(8):
        w = math.radians(i * 45)
        sp = (cx + r * math.sin(w), cy - r * math.cos(w))
        wl, wr = math.radians(i * 45 - 22.5), math.radians(i * 45 + 22.5)
        k = r * 0.30
        l = (cx + k * math.sin(wl), cy - k * math.cos(wl))
        rr = (cx + k * math.sin(wr), cy - k * math.cos(wr))
        t.append(f'<path d="M{cx},{cy}L{l[0]:.1f},{l[1]:.1f}L{sp[0]:.1f},{sp[1]:.1f}Z" fill="#6B4A24" opacity=".85"/>')
        t.append(f'<path d="M{cx},{cy}L{rr[0]:.1f},{rr[1]:.1f}L{sp[0]:.1f},{sp[1]:.1f}Z" fill="#2E2416" opacity=".78"/>')
    # Nebenspitzen, kuerzer
    for i in range(8):
        w = math.radians(i * 45 + 22.5)
        sp = (cx + r * 0.56 * math.sin(w), cy - r * 0.56 * math.cos(w))
        wl, wr = w - math.radians(22.5), w + math.radians(22.5)
        k = r * 0.17
        l = (cx + k * math.sin(wl), cy - k * math.cos(wl))
        rr = (cx + k * math.sin(wr), cy - k * math.cos(wr))
        t.append(f'<path d="M{cx},{cy}L{l[0]:.1f},{l[1]:.1f}L{sp[0]:.1f},{sp[1]:.1f}Z" fill="#6B4A24" opacity=".55"/>')
        t.append(f'<path d="M{cx},{cy}L{rr[0]:.1f},{rr[1]:.1f}L{sp[0]:.1f},{sp[1]:.1f}Z" fill="#2E2416" opacity=".5"/>')
    t.append(f'<circle cx="{cx}" cy="{cy}" r="{r*0.33:.1f}" fill="none" stroke="#2E2416" stroke-width="1.1" opacity=".6"/>')
    t.append(f'<circle cx="{cx}" cy="{cy}" r="{r*0.25:.1f}" fill="none" stroke="#2E2416" stroke-width=".8" opacity=".45"/>')
    # Lilie nach Norden
    t.append(f'<path d="M{cx},{cy-r*1.02:.1f} L{cx-r*0.11:.1f},{cy-r*0.72:.1f} '
             f'L{cx},{cy-r*0.80:.1f} L{cx+r*0.11:.1f},{cy-r*0.72:.1f} Z" fill="#7A2E1C" opacity=".9"/>')
    t.append(f'<text x="{cx}" y="{cy-r*1.12:.1f}" text-anchor="middle" font-size="19" '
             f'font-family="Georgia,serif" fill="#5E3A1E" opacity=".85">T</text>')
    return "".join(t)

# ---- Massstab -------------------------------------------------------
def massstab(x, y, laenge=170, teile=4):
    t = [f'<rect x="{x}" y="{y}" width="{laenge}" height="8" fill="none" stroke="#3B2C18" stroke-width="1.1"/>']
    s = laenge / teile
    for i in range(teile):
        if i % 2 == 0:
            t.append(f'<rect x="{x + i*s:.1f}" y="{y}" width="{s:.1f}" height="8" fill="#3B2C18" opacity=".8"/>')
    t.append(f'<text x="{x}" y="{y-6}" font-size="12.5" font-family="Georgia,serif" fill="#4A3419">0</text>')
    t.append(f'<text x="{x+laenge}" y="{y-6}" text-anchor="end" font-size="12.5" '
             f'font-family="Georgia,serif" fill="#4A3419">100 miglia</text>')
    return "".join(t)

# ---- Orte: Ankerpunkt mit Tintenring --------------------------------
def ortpunkt(href, titel, cx, cy):
    """Der sichtbare Punkt ist klein — ein Tintenpunkt auf Pergament soll
       so aussehen. Die Trefferflaeche darf das nicht sein: ein
       unsichtbarer Kreis davor macht sie fingergerecht. r=20 ist das
       Groesste, was geht, ohne dass sich Paterno und Zafferana
       ueberlappen (42,8 Einheiten Abstand)."""
    return (f'<a href="{href}" class="karte__ort"><title>{titel}</title>'
            f'<circle cx="{cx}" cy="{cy}" r="21" fill="transparent" class="karte__treffer"/>'
            f'<circle cx="{cx}" cy="{cy}" r="7" fill="#F3E6C4" stroke="#6E2414" stroke-width="2.1"/>'
            f'<circle cx="{cx}" cy="{cy}" r="2.4" fill="#6E2414"/></a>')

orte_svg = "".join(ortpunkt(h, t, x, y) for h, t, x, y in orte)

# ---- Gebirge: gezeichnet, nicht gemessen ---------------------------
# Auf Portolanen stehen Berge als kleine Kegelreihen im Inselinneren.
# Die Kette folgt grob der Nordkueste (Madonie, Nebrodi, Peloritani).
KETTE = [(392, 322), (414, 318), (436, 323), (462, 316), (486, 321),
         (512, 315), (538, 320), (564, 314), (590, 319), (616, 312),
         (642, 317), (668, 316),
         (330, 352), (356, 347), (382, 353), (408, 348),
         (470, 392), (496, 387), (522, 393), (548, 388), (574, 394)]

def berg(x, y, b=11, h=13, deckung=.62):
    return (f'<path d="M{x-b},{y} L{x},{y-h} L{x+b},{y} Z" fill="#B99A63" '
            f'stroke="#6B4A24" stroke-width=".8" opacity="{deckung}"/>'
            f'<path d="M{x},{y-h} L{x+b*.45:.1f},{y}" fill="none" stroke="#6B4A24" '
            f'stroke-width=".6" opacity="{deckung*.7:.2f}"/>')

gebirge = "".join(berg(x, y) for x, y in KETTE)

# Der Ätna bekommt seinen eigenen Kegel samt Rauchfahne und den Namen,
# unter dem er auf alten Karten steht.
ATNA = (
    '<path d="M624,392 L646,355 L668,392 Z" fill="#A9accc" fill-opacity="0" />'
    '<path d="M626,392 L646,357 L666,392 Z" fill="#B0905C" stroke="#5E3A1E" '
    'stroke-width="1.1" opacity=".72"/>'
    '<path d="M646,357 L654,392" fill="none" stroke="#5E3A1E" stroke-width=".7" opacity=".6"/>'
    '<path d="M646,353 q7,-10 1,-18 q10,7 5,-12" fill="none" stroke="#7A2E1C" '
    'stroke-width="1.3" opacity=".62" stroke-linecap="round"/>'
    '<text x="600" y="344" text-anchor="end" font-family="Georgia,serif" '
    'font-size="12.5" font-style="italic" fill="#6B4A24" opacity=".92">Mongibello</text>')

# ---- Küstennamen, wie sie der Lotse gebraucht haette ----------------
# Auf echten Portolanen stehen die Namen quer zur Kueste. Hier bleiben
# sie waagerecht, damit sie lesbar sind, und meiden die Betriebspunkte.
NAMEN = [("Palermo", 372, 276, "middle"), ("Messina", 757, 258, "middle"),
         ("Cefalù", 486, 272, "middle"), ("Catania", 702, 440, "start"),
         ("Marsala", 206, 352, "end"), ("Agrigento", 430, 466, "middle"),
         ("Milazzo", 672, 262, "middle")]
namen_svg = "".join(
    f'<text x="{x}" y="{y}" text-anchor="{anker}" font-family="Georgia,serif" '
    f'font-size="12.5" font-style="italic" fill="#5E3A1E" opacity=".86">{n}</text>'
    for n, x, y, anker in NAMEN)

# ---- Meeresnamen ----------------------------------------------------
MEERE = [("MARE TIRRENO", 545, 138, 15), ("MARE IONIO", 790, 470, 15),
         ("CANALE DI SICILIA", 300, 660, 13)]
meere_svg = "".join(
    f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Georgia,serif" '
    f'font-size="{g}" letter-spacing="3.5" fill="#6B4A24" opacity=".5">{n}</text>'
    for n, x, y, g in MEERE)

# ---- Zusammenbau ----------------------------------------------------
karte = f'''<svg viewBox="0 0 {BREITE} {HOEHE}" class="karte" role="img" \
aria-label="Sizilien als Seekarte, mit den Standorten der zwölf Betriebe">
<defs>
<filter id="k-pergament" x="-5%" y="-5%" width="110%" height="110%">
<feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="4" seed="7" result="korn"/>
<feColorMatrix in="korn" type="saturate" values="0" result="grau"/>
<feComponentTransfer in="grau" result="weich">
<feFuncA type="linear" slope=".2"/></feComponentTransfer>
<feComposite in="weich" in2="SourceGraphic" operator="in" result="auflage"/>
<feBlend in="SourceGraphic" in2="auflage" mode="multiply"/>
</filter>
<filter id="k-flecken" x="-10%" y="-10%" width="120%" height="120%">
<feTurbulence type="fractalNoise" baseFrequency=".013" numOctaves="3" seed="21" result="w"/>
<feColorMatrix in="w" type="saturate" values="0"/>
<feComponentTransfer><feFuncA type="table" tableValues="0 0 .55 .1"/></feComponentTransfer>
</filter>
<radialGradient id="k-alterung" cx="50%" cy="46%" r="72%">
<stop offset="0%" stop-color="#EBDCB4" stop-opacity="0"/>
<stop offset="62%" stop-color="#C9A96E" stop-opacity=".2"/>
<stop offset="100%" stop-color="#8A6632" stop-opacity=".62"/>
</radialGradient>
<linearGradient id="k-grund" x1="0" y1="0" x2="1" y2="1">
<stop offset="0%" stop-color="#F0E2BD"/><stop offset="48%" stop-color="#E6D4A9"/>
<stop offset="100%" stop-color="#DCC797"/>
</linearGradient>
</defs>

<rect width="{BREITE}" height="{HOEHE}" fill="url(#k-grund)"/>
<rect width="{BREITE}" height="{HOEHE}" fill="#C6A567" filter="url(#k-flecken)" opacity=".5"/>

<!-- Windrosennetz: erst das feine, dann das Hauptnetz darueber -->
<g fill="none" stroke="#6B4A24" stroke-width=".45" opacity=".13"><path d="{netz_fein}"/></g>
<g fill="none" stroke="#7A2E1C" stroke-width=".7" opacity=".22"><path d="{netz_haupt}"/></g>
<circle cx="{MX}" cy="{MY}" r="{R}" fill="none" stroke="#6B4A24" stroke-width=".8" opacity=".2"/>

<!-- Küstenlinien: unveränderte Geodaten -->
<g fill="none" stroke="#5E4526" stroke-linejoin="round">
<path d="{kueste_gross}" stroke-width="5.5" opacity=".2"/>
<path d="{kueste_klein}" stroke-width="4" opacity=".14"/></g>
<path d="{flaechen[0]}" fill="#CFB884" fill-rule="evenodd" opacity=".95"/>
<path d="{flaechen[1]}" fill="#CFB884" fill-rule="evenodd" opacity=".95"/>
<g fill="none" stroke="#3B2C18" stroke-width="1.9" stroke-linejoin="round">
<path d="{kueste_gross}"/><path d="{kueste_klein}" stroke-width="1.35"/></g>

{gebirge}
{ATNA}
{meere_svg}
{namen_svg}

{rose(806, 168, 62)}
{massstab(636, 672)}

<!-- Kartusche -->
<g>
<path d="M44,44 h312 l18,18 v88 l-18,18 H62 l-18,-18 Z" fill="#F3E7C6" fill-opacity=".92"
 stroke="#5E3A1E" stroke-width="1.7"/>
<path d="M55,55 h292 l9,9 v70 l-9,9 H64 l-9,-9 Z" fill="none" stroke="#7A2E1C"
 stroke-width=".9" opacity=".55"/>
<text x="68" y="90" font-family="Georgia,serif" font-size="26" fill="#43301A"
 letter-spacing="2.5">SICILIA</text>
<text x="68" y="114" font-family="Georgia,serif" font-size="13.5" fill="#6B4A24"
 letter-spacing=".7">Dodici case · Carta dei produttori</text>
<text x="68" y="138" font-family="Georgia,serif" font-size="11.5" fill="#5E4526"
 letter-spacing=".4">Zwölf Betriebe, nach echten Koordinaten</text>
</g>

{orte_svg}

<!-- Alterung und Rahmen zuletzt, damit sie über allem liegen.
     Ohne pointer-events:none fängt die Auflage jeden Klick ab. -->
<rect width="{BREITE}" height="{HOEHE}" fill="url(#k-alterung)" pointer-events="none"/>
<rect width="{BREITE}" height="{HOEHE}" fill="#E8D9B0" filter="url(#k-pergament)"
 opacity=".5" pointer-events="none" style="mix-blend-mode:multiply"/>
<rect x="9" y="9" width="{BREITE-18}" height="{HOEHE-18}" fill="none" stroke="#5E3A1E"
 stroke-width="2.4" opacity=".75" pointer-events="none"/>
<rect x="17" y="17" width="{BREITE-34}" height="{HOEHE-34}" fill="none" stroke="#5E3A1E"
 stroke-width=".9" opacity=".5" pointer-events="none"/>
</svg>'''

# ---- In alle Seiten mit Karte einsetzen -----------------------------
muster = re.compile(r'<svg viewBox="0 0 900 747" class="karte".*?</svg>', re.S)
n = 0
for d in sorted(WURZEL.glob("*.html")):
    q = d.read_text(encoding="utf-8")
    if 'class="karte"' not in q:
        continue
    neu, k = muster.subn(lambda _: karte, q)
    if k:
        d.write_text(neu, encoding="utf-8")
        n += k
print(f"Seekarte in {n} Stellen eingesetzt. Orte: {len(orte)}")
