#!/usr/bin/env python3
"""Biancolilla-Szene: alte Flasche heraus, echte VECOM-Flasche hinein.

Anders als bei Nocellara liegen hier Oliven vor dem Flaschenfuss. Die
werden nach der Retusche aus dem Original zurueckgeholt und nach dem
Einsetzen wieder nach vorn gelegt, sonst steht die Flasche vor ihnen.
"""
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
import pathlib

S = pathlib.Path("/tmp/claude-0/-home-claude/095f984d-85d1-5e8c-8233-bec14519d2a1/scratchpad")
SZENE = pathlib.Path("/home/claude/deploy/assets/img/produkte/olio-bia-1024.webp")

orig = Image.open(SZENE).convert("RGB")
W, H = orig.size
A = np.asarray(orig).astype(np.float32)

X0, X1 = 396, 648        # alte Flasche
Y0, Y1 = 230, 880
RAND = 10

# ---- Retusche: Grundton aus den Raendern, Struktur vom Nachbarn ----
breite = X1 - X0
quelle = A[:, X1 + 10:X1 + 10 + breite][:, ::-1].copy()
q_grund = np.asarray(Image.fromarray(np.clip(quelle, 0, 255).astype(np.uint8))
                     .filter(ImageFilter.GaussianBlur(26))).astype(np.float32)
struktur = quelle - q_grund

links  = A[:, X0 - RAND:X0].mean(axis=1)
rechts = A[:, X1:X1 + RAND].mean(axis=1)
t = np.linspace(0, 1, breite, dtype=np.float32)[None, :, None]
grund = links[:, None, :] * (1 - t) + rechts[:, None, :] * t
grund = np.asarray(Image.fromarray(np.clip(grund, 0, 255).astype(np.uint8))
                   .filter(ImageFilter.GaussianBlur(3))).astype(np.float32)

maske = np.zeros((H, W), np.float32)
maske[Y0:Y1, X0:X1] = 1.0
maske = np.asarray(Image.fromarray((maske * 255).astype(np.uint8))
                   .filter(ImageFilter.GaussianBlur(24))).astype(np.float32) / 255.0

voll = A.copy()
voll[:, X0:X1] = grund + struktur * 0.85
B = A * (1 - maske[:, :, None]) + voll * maske[:, :, None]

# ---- Oliven zuruecksichern -----------------------------------------
# Gruen heisst hier: G deutlich ueber R und B. Nur im unteren Streifen,
# damit Blattgruen an der Wand nicht mitgenommen wird.
r, g, b = A[:, :, 0], A[:, :, 1], A[:, :, 2]
gruen = ((g - r > 6) & (g - b > 18)).astype(np.float32)
feld = np.zeros((H, W), np.float32); feld[720:900, 120:470] = 1.0
om = np.asarray(Image.fromarray((gruen * feld * 255).astype(np.uint8))
                .filter(ImageFilter.GaussianBlur(2))).astype(np.float32) / 255.0
om = np.clip(om * 1.6, 0, 1)
B = B * (1 - om[:, :, None]) + A * om[:, :, None]
oliven = Image.fromarray(np.clip(A, 0, 255).astype(np.uint8))
olivenmaske = Image.fromarray((om * 255).astype(np.uint8))

hintergrund = Image.fromarray(np.clip(B, 0, 255).astype(np.uint8))

# ---- Flasche setzen -------------------------------------------------
flasche = Image.open(S / "schritt2-freigestellt.png").convert("RGBA")
STAND_Y, HOEHE = 845, 672
w = round(flasche.width * HOEHE / flasche.height)
fl = flasche.resize((w, HOEHE), Image.LANCZOS)
X, Y = 520 - w // 2, STAND_Y - HOEHE

rgb, a = fl.convert("RGB"), fl.getchannel("A")
av = np.asarray(a).astype(np.float32)
saum = 9
av[-saum:] *= np.linspace(1.0, 0.0, saum, dtype=np.float32)[:, None]
a = Image.fromarray(av.astype(np.uint8))
rgb = ImageEnhance.Color(rgb).enhance(0.92)
rgb = ImageEnhance.Contrast(rgb).enhance(0.95)
tt = np.asarray(rgb).astype(np.float32)
tt[:, :, 0] *= 1.03; tt[:, :, 2] *= 0.97
fl = Image.merge("RGBA", (*Image.fromarray(np.clip(tt, 0, 255).astype(np.uint8)).split(), a))

sil = a.point(lambda v: 255 if v > 90 else 0)
G = np.asarray(hintergrund).astype(np.float32)
schatten = Image.new("L", (W, H), 0)
sh = 44
schatten.paste(sil.crop((0, HOEHE - 120, w, HOEHE)).resize((int(w * 1.5), sh), Image.LANCZOS),
               (X - int(w * 0.12), STAND_Y - sh // 2 + 4))
sm = np.asarray(schatten.filter(ImageFilter.GaussianBlur(16))).astype(np.float32) / 255.0 * 0.40
G *= (1 - sm[:, :, None] * np.array([0.70, 0.74, 0.80], np.float32))

kontakt = Image.new("L", (W, H), 0)
kontakt.paste(sil.crop((0, HOEHE - 30, w, HOEHE)).resize((w, 15), Image.LANCZOS), (X, STAND_Y - 9))
km = np.asarray(kontakt.filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255.0 * 0.62
G *= (1 - km[:, :, None] * np.array([0.72, 0.76, 0.82], np.float32))

szene = Image.fromarray(np.clip(G, 0, 255).astype(np.uint8))
szene.paste(fl, (X, Y), fl)
# Oliven wieder nach vorn
szene.paste(oliven, (0, 0), olivenmaske)
szene.save(S / "bia-fertig.png")
print("Biancolilla gesetzt:", (X, Y), (w, HOEHE))
