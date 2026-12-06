# VECOM Onlineshop

Sizilianische Spezialitäten. Statisch ausgeliefert, ohne Build-Schritt, ohne Framework,
ohne externe Anfragen. Ordner hochladen, fertig — läuft auf jedem Webspace, auch auf Strato.

---

## Struktur

```
index.html                       Startseite mit Sortiment
produkt-<name>.html              15 Produktseiten, je eigene Adresse
erzeuger.html                    Übersicht der zwölf Betriebe
erzeuger-<name>.html             12 Porträtseiten
rezepte.html                     Übersicht der acht Rezepte
rezept-<name>.html               8 Rezeptseiten
kategorie-<name>.html            5 Warengruppenseiten
404.html                         Seite nicht gefunden
robots.txt · sitemap.xml         43 Adressen
assets/
├── css/vecom.css                Design-Token, Layout, Bewegung
├── js/vecom.js                  Katalog, Warenkorb, Kasse, Dialoge
├── js/sprache.js                Umschaltung Deutsch/Italienisch — siehe SPRACHEN.md
├── js/sprache-it*.js            Wörterbuch in vier Teilen, nur bei IT geladen
├── fonts/
│   ├── playfair.woff2           Variable Schrift 400–900, auf 143 Zeichen reduziert
│   ├── playfair-italic.woff2
│   └── OFL-Playfair-Display.txt Lizenz — muss mit ausgeliefert werden
└── img/
    ├── logo-720.webp            Markenzeichen, Vorderseite der Scheibe
    ├── logo-176.webp            Kopfzeile und Fußzeile
    ├── trinacria-680.webp       Rückseite, wird erst bei Berührung geladen
    ├── kalkputz-1024.webp       Nahtlose Wandtextur
    └── produkte/<id>-680.webp   je Erzeugnis zwei Auflösungen
        produkte/<id>-1024.webp
```

## Wie geladen wird

| Stufe | Was passiert |
|---|---|
| 1 | `index.html` und `vecom.css` — die Seite steht, 104 KB |
| 2 | Schriften und Markenzeichen sind vorgeladen (`rel="preload"`) |
| 3 | Produktfotos erscheinen über einer 20-px-Unschärfe, sobald sie da sind |
| 4 | Die Trinacria auf der Rückseite kommt erst beim ersten Anfassen der Scheibe |

Produktfotos liegen in zwei Auflösungen vor, der Browser wählt über `srcset`/`sizes`
selbst: auf dem Telefon 680 px, auf großen Bildschirmen im Dialog 1024 px.

## Produktseiten

Jedes Erzeugnis hat eine eigene, sprechende Adresse mit eigenem Titel, eigener
Beschreibung, Canonical, Open-Graph-Bild sowie `Product`- und `BreadcrumbList`-Daten.
Ein Klick im Raster öffnet weiterhin den Dialog; Mittelklick, „In neuem Tab öffnen"
und Suchmaschinen bekommen die echte Seite. Die Zurück-Taste schließt den Dialog.

Der Warenkorb überdauert Seitenwechsel und geschlossene Fenster. Beim Laden wird
er gegen den Katalog geprüft: Was es nicht mehr gibt, fliegt raus, Preise kommen
immer aus dem Katalog, nie aus dem Speicher.

## Der Auftakt

Bildschirmfüllende Aufnahme der Oliventerrasse zum Meer, darüber eine langsame
Kamerafahrt als Film. Die Kopfzeile liegt transparent darüber und wird erst beim
Scrollen fest; ein eigener Verlauf hinter ihr hält die Navigation auch über der hellsten
Bildstelle lesbar.

Der Film ist ein **Palindrom** — vorwärts plus rückwärts aneinandergesetzt. Dadurch
springt die Schleife nicht, was bei einer durchgehenden Kamerafahrt sonst sofort
auffiele. Er liegt in zwei Formaten vor (MP4/H.264 und WebM/VP9, je rund 580 bzw.
650 KB) und wird **nur geladen, wenn es sich lohnt**: nicht bei Bewegungsreduktion,
nicht bei aktiviertem Datensparmodus, nicht bei 2G/3G, nicht unter 760 px Breite.
Gestartet wird erst nach dem `load`-Ereignis über `requestIdleCallback` — gemessen bei
443 ms, also nach dem Standbild. Außerhalb des Sichtfelds pausiert er.

## Ein Jahr in Sizilien

Sechs Kapitel zwischen Sortiment und Herkunft, an den Bildlauf gekoppelt: Juni auf
Pantelleria, Juli in den Salinen, September am Ätna, Oktober im Hain und in der Mühle,
Dezember im Lager. Die Bühne bleibt stehen, die Bilder blenden über und fahren langsam
heran, die Kapitel wechseln, rechts läuft eine Monatsleiste mit.

Technisch: kein Fremdcode, nur `requestAnimationFrame`, ein Scroll-Ereignis und
Transformationen. Die Bilder werden erst 1600 px vor Erreichen des Abschnitts geholt —
die Startseite ist bis dahin um rund 470 KB leichter. Bei aktivierter Bewegungsreduktion
löst sich die Bühne auf und alle sechs Kapitel stehen untereinander.

Die Aufnahmen sind mit Higgsfield erzeugt, in einer durchgehenden Bildsprache:
Goldstunde, anamorphotisch, flache Schärfe, Filmkorn.

## Ansichten je Erzeugnis

Drei Aufnahmen pro Ware: Produktansicht, Detail, auf dem Tisch. Der Streifen unter dem
Bild tauscht die Hauptaufnahme — auf der Produktseite wie im Dialog, über dieselbe Logik.
Die Miniaturen laden bereits die 680er Datei, die beim Umschalten dann aus dem
Zwischenspeicher kommt.

In der Einzeldatei-Fassung gibt es nur die Produktansicht; 45 eingebettete Bilder wären
dort nicht vertretbar.

## Warengruppen und Suche

Fünf Warengruppen haben eigene Adressen mit `CollectionPage`-Daten — „Olivenöl kaufen"
ist eine Suchanfrage mit Kaufabsicht, dafür braucht es eine Seite. Die Navigation zeigt
seither dorthin statt auf einen Filteranker.

Die Suche greift über die ganze Seite: 40 Einträge aus Erzeugnissen, Rezepten, Erzeugern
und Warengruppen, gruppiert im Ergebnisfeld, mit Pfeiltasten bedienbar. Umlaute und
Akzente werden normalisiert, „oel" findet also „Olivenöl". Auf der Startseite filtert
sie zusätzlich weiterhin das Raster.

Für die Fehlerseite muss der Server `404.html` ausliefern:

```apache
ErrorDocument 404 /404.html
```

## Rezepte

Acht sizilianische Gerichte mit `Recipe`-Daten: Zutaten, Schritte, Zeiten, Portionen,
Küche. Google zeigt solche Seiten mit Bild, Dauer und Bewertungssternen im Treffer —
das ist der stärkste organische Hebel, den ein Lebensmittelshop hat.

Jede Zutat aus dem Sortiment ist im Rezept direkt verlinkt, jede Produktseite zeigt
umgekehrt „Damit kochen". Bebildert sind die Rezepte aus dem vorhandenen Bestand:
die Tischaufnahmen zeigen ohnehin genau diese Gerichte — kein einziges neues Bild nötig.

Gepflegt in `quelle/rezepte.py`.

## Erzeuger

Zwölf Betriebe, je eine Porträtseite mit Ort, Gründungsjahr, Leitung, Umfang und
den Erzeugnissen, die von dort kommen. Die Karte zeichnet die Standorte auf dieselbe
Küstenlinie, die auch im Herkunftsabschnitt läuft — echte Koordinaten, keine Dekoration.
Auf der Übersicht sind die Punkte anklickbar. `Organization`- und `BreadcrumbList`-Daten
liegen auf jeder Porträtseite; die Angabe „Erzeuger" auf den Produktseiten verlinkt dorthin.

Gepflegt wird das in `shop/erzeuger.py` — eine Quelle für Übersicht, Porträts und
Produktangaben.

## Zustand

Fertig: Katalog mit fünfzehn Erzeugnissen, Filter, Suche, Produktdialog mit Blättern,
Warenkorb, vierstufige Kasse mit Feldprüfung, Rechtstexte, strukturierte Produktdaten,
Tastaturbedienung mit Fokusfalle, Bewegungsreduktion, kein Kontrastverstoß,
kein horizontaler Überlauf von 320 bis 1920 px.

## Vor dem Livegang

1. **Rechtstexte** — die gelb markierten Platzhalter in Impressum, AGB, Widerruf und
   Datenschutz durch echte Unternehmensdaten ersetzen und anwaltlich prüfen lassen.
   Ein unvollständiges Impressum ist abmahnfähig.
2. **Backend und Zahlung** — die Kasse ist Oberfläche. `placeOrder()` in `vecom.js`
   ist die Stelle, an der die Bestellung an den Server geht. Ohne Zahlungsanbieter
   und Bestandsführung ist kein Verkauf möglich.
3. **`og:image`** — zeigt auf `https://www.vecom-onlineshop.de/og-vecom.jpg`.
   Diese Datei anlegen, 1200 × 630 px.
4. **Produktdaten** — Preise, Erntejahre und Erzeugernamen sind plausibel erfunden.
5. **Bildrechte** — die Produktfotos sind KI-erzeugt, die Trinacria stammt aus einer
   fremden Vorlage. Rechte klären.
6. **Auslieferung** — Kompression (Brotli oder gzip) und lange Cache-Zeiten für
   `assets/` einschalten. Beispiel für Apache:

```apache
<IfModule mod_deflate.c>
  AddOutputFilterByType DEFLATE text/html text/css application/javascript image/svg+xml
</IfModule>
<IfModule mod_expires.c>
  ExpiresActive On
  ExpiresByType image/webp "access plus 1 year"
  ExpiresByType font/woff2 "access plus 1 year"
  ExpiresByType text/css   "access plus 1 week"
</IfModule>
```

## Nächste Ausbaustufen

- Bewegtbild im Auftaktkapitel (Higgsfield Bild-zu-Video), mit Standbild als Rückfallebene
- Bewertungen mit `AggregateRating` — erst, wenn es echte Bewertungen gibt. Erfundene
  Bewertungen sind Wettbewerbsverstoß und werden von Google als Spam gewertet.

---

## Was seit dem letzten Stand dazugekommen ist

**Versandkosten** — 14,95 € je Paket bis 10 kg, ab 199 € Warenwert
versandfrei, solange die Sendung in ein Paket passt. Die Rechnung
kennt jetzt Gewichte: jedes Produkt trägt ein Feld `kg:`. Einzelheiten
und der harte Sprung an der 10-kg-Grenze stehen in **VERSAND.md**.

**Sprachumschaltung Deutsch/Italienisch** — ein DE|IT-Segment in der
Menüleiste, Wörterbuch in vier Teilen, nachgeladen nur bei IT. Keine
zweite Seitenfassung. Aufbau, Fallen und Grenzen stehen in
**SPRACHEN.md**.

**Sizilienkarte als Portolankarte** — Pergament, Windrosennetz,
Kompassrose, Kartusche, Gebirge, Küstennamen. Die Küstenlinie bleibt,
was sie war: amtliche Geodaten. Sie liegt jetzt als `quelle/kueste.json`
getrennt vom Zeichenskript `quelle/seekarte.py`, damit ein zweiter Lauf
nicht sein eigenes Ergebnis einliest und die Küste verliert.

**Olivenöl-Produktbilder** — die echte VECOM-Flasche steht in beiden
Studioszenen. Dafür wurde die alte Flasche samt Schatten herausgenommen
(Grundton aus den Rändern, Struktur vom Nachbarstreifen) und die
freigestellte Flasche mit eigenem Stand- und Kontaktschatten gesetzt.
Skripte: `quelle/flasche2.py`, `quelle/montage.py`, `quelle/bia.py`.

## Prüfen

Alle Prüfskripte erwarten einen laufenden Server im Projektordner:

```bash
python3 -m http.server 8731
```

| Skript | Was es prüft |
|---|---|
| `quelle/gesamtlauf.py` | Konsolenfehler, fehlende Dateien, leere Abschnitte, Trefferflächen |
| `quelle/sprachlauf.py` | ob auf Italienisch noch deutsche Zeilen stehen bleiben |
| `quelle/kasse_it.py` | alle vier Kassenschritte auf Italienisch |
| `quelle/kontrast.py` | Kontrast der Sprachwahl, gemessen an echten Pixeln |

Der Kontrastmesser nimmt zwei Bilder auf — eines normal, eines mit
durchsichtiger Schrift — und liest die Farben aus der Differenz. Aus
dem CSS gelesen wäre das falsch, weil die Kopfleiste halbdurchsichtig
vor einem Bild liegt. Er hält außerdem vorher alle Animationen an:
eine laufende Kamerafahrt täuscht sonst eine Buchstabenmaske vor, die
gar keine ist, und meldet 1,02:1 für gut lesbare Schrift.

## Zugänglichkeit: die Kartenpunkte

Die zwölf Betriebspunkte auf der Seekarte haben eine Trefferfläche von
rund 23 px — knapp unter den 24 px, die WCAG 2.2 empfiehlt. Größer geht
nicht: Paternò und Zafferana Etnea liegen nur 43 Karteneinheiten
auseinander, ab einem Radius von 22 würden sich ihre Flächen
überschneiden und man träfe den falschen Betrieb.

Das ist vertretbar, weil es für dieselbe Funktion einen zweiten Weg
gibt: unter der Karte steht auf `erzeuger.html` jeder Betrieb als große
Kachel, und von jeder Porträtseite führt ein Verweis dorthin zurück.
WCAG lässt die Unterschreitung genau dafür zu. `quelle/gesamtlauf.py`
weist die Punkte deshalb getrennt aus, damit sie keine echten Befunde
verdecken.

## Erzeuger vorerst herausgenommen

Seit 6.12.2026 sind die zwölf Erzeugerseiten, der Menüpunkt und die
Erzeugerangaben in den Datenblättern entfernt. Beim Olivenöl stehen
jetzt Uwe Vetter & Teresa Ceresi. Die alten Seiten liegen in der
Git-Historie (Stand vor dem Commit „Erzeuger vorerst heraus“) und
lassen sich mit `git checkout <commit> -- erzeuger*.html` zurückholen;
die Seekarte dazu baut `quelle/seekarte.py` aus `quelle/kueste.json`.
Auf dem Webspace leitet die `.htaccess` die alten Adressen auf die
Startseite um.

## Was offen ist

- Die Versandgewichte sind geschätzt. Echte Wiegewerte gehören in
  `VERSAND.md` und in die `kg:`-Felder.
- Die Rechtstexte sind ein Gerüst mit gelb markierten Platzhaltern.
  Vor dem Livegang müssen die echten Firmendaten hinein, und ein
  Anwalt muss darübersehen.
- Die italienischen Rechtstexte sind sprachlich übersetzt, aber nicht
  an das italienische Verbraucherrecht angepasst.
- `placeOrder()` löst keine Bestellung aus — dort gehört eine echte
  Schnittstelle hin.
- Das Kapitel Agrigento ist das einzige ohne Bewegtbild.
