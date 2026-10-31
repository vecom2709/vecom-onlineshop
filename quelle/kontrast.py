"""Misst den Kontrast der Sprachwahl an echten Pixeln.

Zwei Aufnahmen: einmal normal, einmal mit durchsichtiger Schrift.
Die Differenz ist die Buchstabenmaske — daraus Vorder- und
Hintergrundfarbe. Aus CSS gelesen waere es falsch, weil der Kopf
halbdurchsichtig vor einem Bild liegt.
"""
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np, io, sys

def leucht(c):
    c = np.asarray(c, float) / 255
    c = np.where(c <= .03928, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]

def verhaeltnis(a, b):
    la, lb = leucht(a), leucht(b)
    hell, dunkel = max(la, lb), min(la, lb)
    return (hell + .05) / (dunkel + .05)

with sync_playwright() as p:
    b = p.chromium.launch(); s = b.new_page(viewport={"width": 1280, "height": 900})
    s.goto("http://localhost:8731/index.html", wait_until="networkidle")
    s.wait_for_timeout(2200)
    # Alles anhalten: eine laufende Animation taeuscht sonst eine
    # Maske vor, die gar keine Schrift ist.
    s.evaluate("""() => { document.querySelectorAll('video').forEach(v=>v.pause());
      const h=document.createElement('style'); h.id='halt';
      h.textContent='*,*::before,*::after{animation-play-state:paused !important;transition:none !important}';
      document.head.appendChild(h); }""")
    s.wait_for_timeout(300)
    for knopf in ["de", "it"]:
        el = s.query_selector(f'.sprachwahl [data-sprache={knopf}]')
        a = Image.open(io.BytesIO(el.screenshot())).convert("RGB")
        # Nur die Schrift durchsichtig, nicht das Element: visibility
        # wuerde auch die Flaeche nehmen, gegen die wir messen.
        s.evaluate("""() => { const h=document.createElement('style'); h.id='blind';
          h.textContent='.sprachwahl button{color:transparent !important}';
          document.head.appendChild(h); }""")
        s.wait_for_timeout(120)
        c = Image.open(io.BytesIO(el.screenshot())).convert("RGB")
        s.evaluate("() => document.getElementById('blind')?.remove()")
        s.wait_for_timeout(100)
        A, C = np.asarray(a, int), np.asarray(c, int)
        maske = np.abs(A - C).sum(axis=2) > 24
        if maske.sum() < 8:
            print(f"  {knopf.upper()}: keine Schrift gefunden"); continue
        # Nicht mitteln: die weichen Buchstabenkanten sind halb
        # Hintergrund und druecken jeden Wert. WCAG meint die
        # tatsaechliche Schriftfarbe, also die Kernpixel.
        pixel = A[maske]
        hell = np.asarray([leucht(q) for q in pixel])
        hinten = C[~maske].mean(axis=0)
        dunkler = hell.mean() < leucht(hinten)
        grenze = np.percentile(hell, 12 if dunkler else 88)
        kern = pixel[hell <= grenze] if dunkler else pixel[hell >= grenze]
        vorn = kern.mean(axis=0) if len(kern) else pixel.mean(axis=0)
        v = verhaeltnis(vorn, hinten)
        print(f"  {knopf.upper()}: {v:.2f}:1   Schrift {tuple(vorn.astype(int))} "
              f"auf {tuple(hinten.astype(int))}   {'ok' if v >= 4.5 else 'ZU SCHWACH (4,5 nötig)'}")
    b.close()
