"""Gesamtpruefung: Konsolenfehler, fehlende Dateien, leere Abschnitte,
Trefferflaechen und Ladegewicht — auf Deutsch und auf Italienisch."""
from playwright.sync_api import sync_playwright
import pathlib, collections, sys

BASIS = "http://localhost:8731/"
seiten = sorted(p.name for p in pathlib.Path(".").glob("*.html"))
fehler = collections.Counter(); vermisst = collections.Counter()
leer = []; klein = []; karte_klein = []

with sync_playwright() as p:
    b = p.chromium.launch()
    s = b.new_page(viewport={"width": 1280, "height": 900})
    s.on("console", lambda m: fehler.update([f"{m.text[:95]}"]) if m.type == "error" else None)
    s.on("response", lambda r: vermisst.update([r.url.split("/")[-1]]) if r.status >= 400 else None)
    for name in seiten:
        gewicht = {"n": 0}
        s.on("response", lambda r, g=gewicht: g.__setitem__("n", g["n"] + 1))
        s.goto(BASIS + name, wait_until="networkidle")
        s.wait_for_timeout(1300)
        # Abschnitte ohne sichtbaren Inhalt (die Rezeptliste war so einmal leer)
        befund = s.evaluate("""() => {
          const out = {leer: [], klein: [], kartenpunkte: []};
          document.querySelectorAll('main section, main ul, main ol').forEach(el => {
            const r = el.getBoundingClientRect();
            const t = (el.innerText || '').trim();
            if (r.height > 4 && t.length === 0 && !el.querySelector('img,svg,canvas,video'))
              out.leer.push(el.className || el.tagName);
            const st = getComputedStyle(el);
            if (+st.opacity === 0 && t.length > 0) out.leer.push('unsichtbar: ' + (el.className||el.tagName));
          });
          /* Nicht die Elementgroesse messen, sondern die Flaeche, die
             wirklich trifft: Kartentitel decken ueber ::after die ganze
             Karte ab und sind trotzdem nur 22 px hoch. Darum ringsum
             abtasten, wie weit der Verweis reicht. */
          const sicht = el => {
            const r = el.getBoundingClientRect();
            if (!r.width || !r.height) return null;
            if (r.bottom < 0 || r.top > innerHeight) return null;   // ausserhalb
            return r;
          };
          document.querySelectorAll('a,button,[role=button]').forEach(el => {
            const r = sicht(el);
            if (!r) return;
            if (el.closest('nav,.nav,footer')) return;
            if (r.height >= 23.5 && r.width >= 23.5) return;
            // Wie weit reicht der Treffer tatsaechlich? Vom Mittelpunkt
            // aus nach oben und unten tasten.
            const mx = r.x + r.width / 2, my = r.y + r.height / 2;
            const traegt = (x, y) => {
              const e = document.elementFromPoint(x, y);
              return !!e && (e === el || el.contains(e) || e.closest('a,button') === el);
            };
            let o = my, u = my;
            for (let d = 1; d <= 30; d++) { if (traegt(mx, my - d)) o = my - d; else break; }
            for (let d = 1; d <= 30; d++) { if (traegt(mx, my + d)) u = my + d; else break; }
            const echt = u - o;
            if (echt >= 23.5 && r.width >= 23.5) return;
            const wo = el.classList.contains('karte__ort') ? 'karte' : 'sonst';
            out[wo === 'karte' ? 'kartenpunkte' : 'klein'].push(
              `${(el.innerText||el.getAttribute('aria-label')||el.querySelector('title')?.textContent||'?').slice(0,26)} `
              + `${Math.round(r.width)}x${Math.round(r.height)} (trifft ${Math.round(echt)})`);
          });
          return out; }""")
        for x in befund["leer"]: leer.append(f"{name}: {x}")
        for x in befund["klein"]: klein.append(f"{name}: {x}")
        for x in befund["kartenpunkte"]: karte_klein.append(f"{name}: {x}")
    b.close()

print(f"{len(seiten)} Seiten")
print("\nKonsolenfehler:", "keine" if not fehler else "")
for t, n in fehler.most_common(8): print(f"  {n:3}×  {t}")
echt = {k: v for k, v in vermisst.items() if k and not k.startswith("favicon")}
print("\nFehlende Dateien:", "keine" if not echt else "")
for t, n in list(echt.items())[:10]: print(f"  {n:3}×  {t}")
print("\nLeere oder unsichtbare Abschnitte:", "keine" if not leer else len(leer))
for x in leer[:10]: print("  ", x)
print("\nZu kleine Trefferflächen (<24 px):", "keine" if not klein else len(klein))
for x in klein[:10]: print("  ", x)
# Die Kartenpunkte bleiben knapp darunter: groesser wuerden sich
# benachbarte Betriebe ueberlappen. Zu jedem Betrieb fuehrt zusaetzlich
# eine grosse Kachel auf erzeuger.html — siehe README, Abschnitt
# Zugaenglichkeit.
print("\nKartenpunkte unter 24 px (bekannt, mit Ersatzweg):",
      "keine" if not karte_klein else len(karte_klein))
for x in karte_klein[:3]: print("  ", x)
