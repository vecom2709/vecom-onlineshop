#!/usr/bin/env python3
"""Setzt die freigestellte VECOM-Flasche auf den rekonstruierten Sims.

Das Licht in der Szene kommt von links aus dem Fenster, also faellt der
Schatten nach rechts hinten und laeuft weich aus. Die Flasche bekommt
denselben warmen Grundton wie die Szene, sonst wirkt sie aufgeklebt.
"""
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
import pathlib

S = pathlib.Path("/tmp/claude-0/-home-claude/095f984d-85d1-5e8c-8233-bec14519d2a1/scratchpad")
hintergrund = Image.open(S / "hintergrund.png").convert("RGB")
flasche     = Image.open(S / "schritt2-freigestellt.png").convert("RGBA")
W, H = hintergrund.size

# --- Flasche auf Standhoehe bringen ---------------------------------
# Der Sims liegt an der Standstelle bei y ~ 862; die Flasche soll mit
# dem Boden genau dort aufsetzen.
STAND_Y = 862
HOEHE   = 726                       # Bildhoehe der Flasche in der Szene
w = round(flasche.width * HOEHE / flasche.height)
fl = flasche.resize((w, HOEHE), Image.LANCZOS)
X = 500 - w // 2                    # Mitte der alten Standstelle
Y = STAND_Y - HOEHE

# --- Farbstimmung angleichen ----------------------------------------
# Die Szene ist waermer und etwas flauer als der Freisteller.
rgb, a = fl.convert("RGB"), fl.getchannel("A")
# Die Freistellkante am Boden zeichnet sonst eine helle Linie auf den
# Stein. Die letzten Zeilen weich auslaufen lassen, dann setzt das Glas
# auf statt davor zu schweben.
import numpy as _np
_a = _np.asarray(a).astype(_np.float32)
_saum = 9
_verlauf = _np.linspace(1.0, 0.0, _saum, dtype=_np.float32)[:, None]
_a[-_saum:] *= _verlauf
a = Image.fromarray(_a.astype(_np.uint8))
rgb = ImageEnhance.Color(rgb).enhance(0.92)
rgb = ImageEnhance.Contrast(rgb).enhance(0.95)
t = np.asarray(rgb).astype(np.float32)
t[:, :, 0] *= 1.025                 # warmer Stich wie das Fensterlicht
t[:, :, 2] *= 0.975
rgb = Image.fromarray(np.clip(t, 0, 255).astype(np.uint8))
fl = Image.merge("RGBA", (*rgb.split(), a))

# --- Schatten --------------------------------------------------------
# Form aus der Silhouette, flach gedrueckt und nach rechts gelegt.
sil = a.point(lambda v: 255 if v > 90 else 0)
sch_h = 46
sch = sil.crop((0, HOEHE - 120, w, HOEHE)).resize((int(w * 1.55), sch_h), Image.LANCZOS)
leinwand = Image.new("L", (W, H), 0)
leinwand.paste(sch, (X - int(w * 0.14), STAND_Y - sch_h // 2 + 4))
leinwand = leinwand.filter(ImageFilter.GaussianBlur(17))

grund = np.asarray(hintergrund).astype(np.float32)
sm = np.asarray(leinwand).astype(np.float32) / 255.0 * 0.42
grund *= (1 - sm[:, :, None] * np.array([0.70, 0.74, 0.80], np.float32))

# Kontaktschatten: schmal, dunkel, direkt unter dem Glas.
kontakt = Image.new("L", (W, H), 0)
k = sil.crop((0, HOEHE - 30, w, HOEHE)).resize((w, 15), Image.LANCZOS)
kontakt.paste(k, (X, STAND_Y - 9))
km = np.asarray(kontakt.filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255.0 * 0.62
grund *= (1 - km[:, :, None] * np.array([0.72, 0.76, 0.82], np.float32))

szene = Image.fromarray(np.clip(grund, 0, 255).astype(np.uint8))
szene.paste(fl, (X, Y), fl)
szene.save(S / "olio-fertig.png")
print("Flasche gesetzt:", (X, Y), "Groesse", (w, HOEHE))
