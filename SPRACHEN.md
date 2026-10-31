# Sprachumschaltung Deutsch / Italienisch

## Wie es gebaut ist

Es gibt keinen zweiten Seitenbaum. Die 44 Seiten bleiben auf Deutsch,
und `assets/js/sprache.js` schreibt sie im Browser um, wenn jemand auf
**IT** stellt. Das hält den Pflegeaufwand bei einer Fassung: wer einen
deutschen Satz ändert, muss nicht zwei Dateien anfassen — nur den
passenden Wörterbucheintrag nachziehen.

Der Preis dafür: die italienische Fassung hat keine eigene Adresse und
wird von Suchmaschinen nicht als eigene Sprachfassung erfasst. Wenn das
wichtig wird, ist der Weg ein zweiter Seitenbaum unter `/it/` mit
`hreflang`-Verweisen. Dafür lässt sich dasselbe Wörterbuch verwenden.

## Die Dateien

| Datei | Inhalt |
|---|---|
| `assets/js/sprache.js` | Mechanik: Wähler, Umschalten, Beobachter |
| `assets/js/sprache-it.js` | Teil 1 — Gerüst, Navigation, Fuß, Kasse |
| `assets/js/sprache-it-2.js` | Teil 2 — Produkte, Datenblätter |
| `assets/js/sprache-it-3.js` | Teil 3 — Startseite, Kategorien, Erzeuger, Rezepte |
| `assets/js/sprache-it-4.js` | Teil 4 — Rechts- und Serviceseiten |

Die vier Teile werden erst geladen, wenn jemand auf IT stellt. Wer auf
Deutsch bleibt, lädt keine einzige davon. Die Wahl merkt sich der
Browser in `localStorage` unter `vecom-sprache`.

## Der Wähler

Ein DE|IT-Segment, sichtbar in der Menüleiste links neben den
Werkzeug-Knöpfen — nicht in einem Untermenü. 40 px hoch, am Telefon
schmaler, aber mit voller Trefferfläche. `aria-pressed` sagt
Screenreadern, welche Sprache aktiv ist.

## Einen Text ergänzen

Schlüssel ist der deutsche Text **genau so, wie er in der Seite steht**,
mit zusammengefasstem Leerraum: aus

```html
<p>Wir kaufen dort ein, wo geerntet wird: bei zwölf
   Familienbetrieben zwischen Trapani und Bronte.</p>
```

wird der Schlüssel

```js
"Wir kaufen dort ein, wo geerntet wird: bei zwölf Familienbetrieben zwischen Trapani und Bronte."
```

Mehrzeilige Absätze normalisiert `sprache.js` selbst (`\s+` → ein
Leerzeichen), bevor es nachschlägt. Der Eintrag gehört in den Teil, der
zum Seitenbereich passt.

## Drei Fallen, die schon zugeschnappt sind

**Der Beobachter löst sich selbst aus.** Warenkorb und Kasse bauen ihre
Inhalte zur Laufzeit. Ein `MutationObserver` nimmt sie mit — aber seine
eigene Änderung ist wieder eine Mutation. Ohne die Sperre `laeuft`
dreht sich das endlos und die Seite steht.

**`textContent` verschluckt Kindelemente.** Ein `<li>`, das ein `<p>`
enthält, darf nicht über `textContent` ersetzt werden: das `<p>` wäre
weg und die Liste um einen Eintrag kürzer. `ersetzbar()` lässt nur
Elemente durch, deren Kinder ausschließlich `span`, `b`, `i`, `em` oder
`strong` sind.

**Gleicher Text, zwei Bedeutungen.** Ein globales Wörterbuch kennt
keinen Zusammenhang. Die Hero-Überschrift ist auf drei Zeilen verteilt
(„Sizilien," / „in Gläsern" / „abgefüllt.") — jede Zeile wird einzeln
nachgeschlagen, also muss jede für sich stimmen *und* zusammen einen
Satz ergeben. Wer so einen Eintrag ändert, liest die anderen Zeilen mit.

## Was die Übersetzung nicht leistet

Teil 4 ist eine **sprachliche** Übersetzung der deutschen Rechtstexte,
keine Anpassung an italienisches Recht. Wer in Italien verkauft,
braucht Texte nach Codice del Consumo, geprüft von jemandem, der dieses
Recht kennt. Dasselbe gilt für Impressum und Datenschutzerklärung.

Die Preise bleiben in Euro, die Versandstaffel bleibt wie in
`VERSAND.md` beschrieben.

## Prüfen

```bash
python3 -m http.server 8731          # im Projektordner
python3 quelle/sprachlauf.py         # alle Seiten, meldet deutsche Reste
```

Das Prüfskript schaltet jede Seite auf Italienisch und sucht nach
Zeilen mit mindestens zwei deutschen Signalwörtern. Was es meldet,
fehlt im Wörterbuch.
