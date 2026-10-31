#!/usr/bin/env python3
"""Stellt die VECOM-Flasche vom weissen Produktfoto frei.

Erster Schritt der Bildkette:
    freistellen.py  ->  flasche2.py (Hintergrund)  ->  montage.py / bia.py

Aufruf: python3 freistellen.py <quellbild.jpg> <ziel.png>
"""
import sys, pathlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

if len(sys.argv) != 3:
    sys.exit(__doc__)
quelle, ziel = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])

fl = Image.open(quelle).convert("RGB")
f = np.asarray(fl).astype(np.float32)

# Weiss ist Hintergrund. Der Abstand zu Weiss ergibt die Deckung —
# weich, damit Glaskanten und der helle Verschluss nicht ausfransen.
abstand = 255.0 - f.min(axis=2)
alpha = np.clip((abstand - 6) / 22.0, 0, 1)

# Helle Flaechen im Etikett sind nicht Hintergrund: Loecher schliessen.
voll = ndimage.binary_fill_holes(alpha > 0.35)
alpha = np.maximum(alpha, voll.astype(np.float32))

# Nur die groesste zusammenhaengende Flaeche behalten, Staub verwerfen.
lab, n = ndimage.label(alpha > 0.2)
if n > 1:
    groessen = ndimage.sum(alpha > 0.2, lab, range(1, n + 1))
    alpha = alpha * (lab == (int(np.argmax(groessen)) + 1))

alpha = np.asarray(
    Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
).astype(np.float32) / 255.0

frei = Image.fromarray(np.dstack([f, alpha[:, :, None] * 255]).astype(np.uint8), "RGBA")
frei.save(ziel)
print(f"{ziel}  {frei.size}  Deckung im Mittel {alpha.mean():.3f}")
