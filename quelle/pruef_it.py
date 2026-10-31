from playwright.sync_api import sync_playwright
import re, sys
SIGNAL = re.compile(r'\b(der|die|das|und|wird|werden|nicht|sich|aus|mit|für|von|dem|den|'
                    r'ist|sind|wir|Sie|Ihre|oder|auf|ein|eine|einen|bei|nach|zum|zur)\b')
seiten = sys.argv[1:] or ["index.html"]
with sync_playwright() as p:
    b = p.chromium.launch()
    for name in seiten:
        s = b.new_page(viewport={"width": 1280, "height": 900})
        s.goto("http://localhost:8731/" + name, wait_until="networkidle")
        s.wait_for_timeout(1800)
        s.click(".sprachwahl [data-sprache=it]")
        s.wait_for_timeout(1500)
        text = s.inner_text("body")
        zeilen = [z.strip() for z in text.split("\n") if z.strip()]
        offen = [z for z in zeilen if len(SIGNAL.findall(z)) >= 2]
        print(f"\n=== {name}: {len(offen)} von {len(zeilen)} Zeilen noch deutsch")
        for z in offen[:12]:
            print("   ", z[:110])
        s.close()
    b.close()
