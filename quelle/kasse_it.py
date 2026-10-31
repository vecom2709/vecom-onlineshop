"""Faehrt die Kasse auf Italienisch ab und meldet deutsche Reste."""
from playwright.sync_api import sync_playwright
import re
SIGNAL = re.compile(r'\b(der|die|das|und|wird|werden|nicht|sich|aus|mit|für|von|dem|den|ist|'
                    r'sind|wir|Sie|Ihre|Ihren|oder|auf|ein|eine|einen|bei|nach|zum|zur|bitte|'
                    r'Bitte|keine|dürfen|möchten|soll|haben|wie|wohin)\b')
def rest(s, wo):
    offen = [z.strip() for z in s.inner_text("body").split("\n")
             if len(SIGNAL.findall(z)) >= 2]
    print(f"\n[{wo}] {len(offen)} deutsche Zeilen")
    for z in offen[:10]: print("   ", z[:110])

with sync_playwright() as p:
    b = p.chromium.launch(); s = b.new_page(viewport={"width": 1280, "height": 1000})
    fehler = []
    s.on("console", lambda m: fehler.append(m.text) if m.type == "error" else None)
    s.goto("http://localhost:8731/index.html", wait_until="networkidle"); s.wait_for_timeout(2000)
    s.click(".sprachwahl [data-sprache=it]"); s.wait_for_timeout(1300)
    s.query_selector("[data-add]").click(); s.wait_for_timeout(500)
    s.click("#cartToggle"); s.wait_for_timeout(900)
    rest(s, "Warenkorb")
    s.click("text=Vai alla cassa"); s.wait_for_timeout(1500)
    rest(s, "Kasse 1 — Indirizzo")
    for feld, wert in [("#vn","Mario"),("#nn","Rossi"),("#str","Via Roma 1"),
                       ("#plz","92021"),("#ort","Aragona"),("#mail","m@example.com")]:
        el = s.query_selector(feld)
        if el: el.fill(wert)
    # Erster Weiter-Knopf
    for text in ["Avanti alla spedizione", "Avanti", "Weiter"]:
        k = s.query_selector(f"text={text}")
        if k: k.click(); break
    s.wait_for_timeout(1100); rest(s, "Kasse 2 — Spedizione")
    for text in ["Avanti al pagamento", "Avanti"]:
        k = s.query_selector(f"text={text}")
        if k: k.click(); break
    s.wait_for_timeout(1100); rest(s, "Kasse 3 — Pagamento")
    for text in ["Verifica l’ordine", "Verifica", "Avanti"]:
        k = s.query_selector(f"text={text}")
        if k: k.click(); break
    s.wait_for_timeout(1100); rest(s, "Kasse 4 — Verifica")
    print("\nFehler:", [x for x in fehler if "404" not in x][:4] or "keine")
    b.close()
