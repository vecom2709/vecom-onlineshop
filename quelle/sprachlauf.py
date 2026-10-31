"""Prueft alle Seiten auf Italienisch und meldet, was deutsch blieb."""
from playwright.sync_api import sync_playwright
import pathlib, re, collections, json

SIGNAL = re.compile(r'\b(der|die|das|und|wird|werden|nicht|sich|aus|mit|für|von|dem|den|'
                    r'ist|sind|wir|Sie|Ihre|oder|auf|ein|eine|einen|bei|nach|zum|zur|'
                    r'keine|kein|dass|wie|wenn|aber|sehr|mehr|durch|über|unter)\b')
seiten = sorted(p.name for p in pathlib.Path(".").glob("*.html"))
offen = collections.Counter(); fehler = collections.Counter()

with sync_playwright() as p:
    b = p.chromium.launch()
    s = b.new_page(viewport={"width": 1280, "height": 900})
    s.on("console", lambda m: fehler.update([m.text[:90]]) if m.type == "error" else None)
    for name in seiten:
        s.goto("http://localhost:8731/" + name, wait_until="networkidle")
        s.wait_for_timeout(1200)
        if not s.query_selector(".sprachwahl [data-sprache=it]"):
            offen.update([f"KEIN WAEHLER: {name}"]); continue
        s.click(".sprachwahl [data-sprache=it]")
        s.wait_for_timeout(1100)
        for z in s.inner_text("body").split("\n"):
            z = z.strip()
            if len(SIGNAL.findall(z)) >= 2:
                offen.update([z[:120]])
    b.close()

print(f"{len(seiten)} Seiten geprüft")
print(f"Deutsch gebliebene Zeilen (eindeutig): {len(offen)}")
for t, n in offen.most_common(40):
    print(f"  {n:3}×  {t}")
if fehler:
    print("\nKonsolenfehler:")
    for t, n in fehler.most_common(6): print(f"  {n:3}×  {t}")
