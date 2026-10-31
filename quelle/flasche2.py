#!/usr/bin/env python3
"""Hintergrund ohne Naht: Grundton aus den Raendern interpolieren,
Struktur (Putzkorn, Steinkante) aus dem Klonstreifen uebernehmen.

Das Original wird separat gehalten — sonst mischt die Rekonstruktion
gegen ihr eigenes Ergebnis und zieht den Bereich flach.
"""
import numpy as np
from PIL import Image, ImageFilter
import pathlib

SZENE = pathlib.Path("/home/claude/deploy/assets/img/produkte/olio-noc-1024.webp")
ZIEL  = pathlib.Path("/tmp/claude-0/-home-claude/095f984d-85d1-5e8c-8233-bec14519d2a1/scratchpad")

orig = Image.open(SZENE).convert("RGB")
W, H = orig.size
A = np.asarray(orig).astype(np.float32)

X0, X1 = 398, 648          # Bereich der alten Flasche, mit Luft
Y0, Y1 = 110, 920
RAND   = 10                # wie viele Spalten den Grundton liefern

breite = X1 - X0
QX0 = X1 + 10
quelle = A[:, QX0:QX0 + breite][:, ::-1].copy()      # gespiegelt

# Struktur = Quelle minus ihr eigener Grundton (starker Weichzeichner).
q_img  = Image.fromarray(np.clip(quelle, 0, 255).astype(np.uint8))
q_grund = np.asarray(q_img.filter(ImageFilter.GaussianBlur(26))).astype(np.float32)
struktur = quelle - q_grund

# Grundton: zeilenweise linear zwischen linkem und rechtem Rand.
links  = A[:, X0 - RAND:X0].mean(axis=1)             # (H,3)
rechts = A[:, X1:X1 + RAND].mean(axis=1)
t = np.linspace(0, 1, breite, dtype=np.float32)[None, :, None]
grund = links[:, None, :] * (1 - t) + rechts[:, None, :] * t

# Senkrecht leicht glaetten, damit zeilenweises Rauschen nicht streift.
grund = np.asarray(
    Image.fromarray(np.clip(grund, 0, 255).astype(np.uint8))
        .filter(ImageFilter.GaussianBlur(3))
).astype(np.float32)

ersatz = grund + struktur * 0.85

maske = np.zeros((H, W), np.float32)
maske[Y0:Y1, X0:X1] = 1.0
maske = np.asarray(
    Image.fromarray((maske * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(24))
).astype(np.float32) / 255.0
# Nicht aufsteilen: ein harter Saum faellt staerker auf als der
# schwache Rest der alten Kante, den die neue Flasche ohnehin deckt.

voll = A.copy()
voll[:, X0:X1] = ersatz
B = A * (1 - maske[:, :, None]) + voll * maske[:, :, None]

Image.fromarray(np.clip(B, 0, 255).astype(np.uint8)).save(ZIEL / "hintergrund.png")
print("Hintergrund geschrieben")
