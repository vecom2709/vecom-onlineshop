# Versandkosten

## Die Staffel

| Fall | Kosten |
|---|---|
| Bestellung bis 10 kg | **14,95 €** |
| Bestellung über 10 kg | 14,95 € je angefangenem Paket zu 10 kg |
| Ab **199 €** Warenwert **und** bis 10 kg | **versandfrei** |
| Ab 199 € Warenwert, aber über 10 kg | jedes Paket wird berechnet |
| Schweiz | 14,95 € je Paket, keine Befreiung, zzgl. Zoll und Einfuhrumsatzsteuer |
| Express | 6,00 € Aufschlag auf den jeweiligen Betrag |

## Der harte Sprung

Die Befreiung hängt an zwei Bedingungen zugleich. Eine Bestellung über
199 € mit 9,8 kg ist versandfrei; dieselbe Bestellung mit 10,2 kg
kostet 29,90 €, weil sie zwei Pakete braucht und die Befreiung nur
greift, solange alles in ein Paket passt.

Das ist beabsichtigt — die Vorgabe lautete „bis 10 kg" — aber es ist
eine Kante, an der ein Kunde sich stößt. Der Warenkorb sagt deshalb
ausdrücklich, was los ist, statt nur eine Zahl zu zeigen:

> Warenwert erreicht — aber 11,4 kg passen nicht in ein Paket.
> 2 Pakete à 14,95 €.

Seit die Nocellara in der Literflasche kommt (1,60 kg), trifft das
jede größere Ölbestellung: Acht Flaschen überschreiten mit 199,20 €
zwar den Warenwert, wiegen aber 12,80 kg. Eine Bestellung aus reinen
Literflaschen wird damit nie versandfrei — sie erreicht die 199 € erst
bei einem Gewicht, das in kein einziges Paket mehr passt.

Wenn das auf Dauer stört, gibt es zwei Auswege: die Befreiung auch für
das erste Paket schwerer Bestellungen gelten lassen (dann kostet die
11,4-kg-Bestellung 14,95 € statt 29,90 €), oder die Gewichtsgrenze
anheben. Beides sind zwei Zeilen in `shipFrei()`.

## Wo die Zahlen stehen

`assets/js/vecom.js`, ganz oben bei der Versandrechnung:

```js
const VERSAND_PREIS = 14.95;   /* je Paket */
const VERSAND_FREI  = 199;     /* Warenwert, ab dem ein Paket frei ist */
const PAKET_KG      = 10;      /* Hoechstgewicht je Paket */
```

Wer sie ändert, muss drei weitere Stellen nachziehen, weil sie den
Betrag ausschreiben:

1. die AGB und die Versandseite in `vecom.js` (§ 3 und der Abschnitt
   „Kosten"),
2. die Hinweiszeilen in den 44 HTML-Seiten (`quelle/versandtexte.py`
   macht das in einem Lauf),
3. das italienische Wörterbuch `assets/js/sprache-it-4.js`.

## Versandgewichte

Jedes Produkt trägt ein Feld `kg:` — Füllmenge plus Glas oder Flasche
plus Anteil Umkarton:

| Produkt | kg | Produkt | kg |
|---|---|---|---|
| Olivenöl Nocellara 1 l | 1,60 | Oliven 314 ml | 0,60 |
| Olivenöl Biancolilla 500 ml | 0,95 | Kapern 100 g | 0,28 |
| Weinessig 500 ml | 0,95 | Tomaten 280 g | 0,55 |
| Zitronenmarmelade 340 g | 0,62 | Pesto 190 g | 0,40 |
| Blutorangen-Konfitüre 340 g | 0,62 | Meersalz 500 g | 0,56 |
| Pistaziencreme 200 g | 0,42 | Oregano 30 g | 0,06 |
| Zagara-Honig 250 g | 0,50 | Geschenkkiste | 3,00 |
| Mandeln 250 g | 0,30 | | |

**Diese Werte sind geschätzt.** Sie stimmen in der Größenordnung, aber
nicht auf die Stelle. Sobald die Ware tatsächlich auf der Waage stand,
gehören die echten Werte hier hinein — sie entscheiden darüber, ob eine
Bestellung ein Paket kostet oder zwei. Ein Produkt ohne `kg:` wird mit
0,5 kg gerechnet.

## Nachrechnen

```bash
node -e '…'   # siehe quelle/versand.py, Abschnitt am Ende
```

Geprüfte Fälle (Stand der letzten Prüfung):

| Warenkorb | Wert | Gewicht | Pakete | Versand |
|---|---|---|---|---|
| 1 Olivenöl Nocellara (1 l) | 24,90 € | 1,60 kg | 1 | 14,95 € |
| 2 Geschenkkisten | 118,00 € | 6,00 kg | 1 | 14,95 € |
| 3 Kisten + 1 Olivenöl (1 l) | 201,90 € | 10,60 kg | 2 | 29,90 € |
| 4 Geschenkkisten | 236,00 € | 12,00 kg | 2 | 29,90 € |
| 8 Olivenöl Nocellara (1 l) | 199,20 € | 12,80 kg | 2 | 29,90 € |
