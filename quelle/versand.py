#!/usr/bin/env python3
# Traegt Versandgewichte in die Produktdaten ein und stellt die
# Versandrechnung auf die neue Staffel um:
#   14,95 € bis 10 kg;  ab 199 € Warenwert und bis 10 kg versandfrei.
import re, sys, pathlib

DATEI = pathlib.Path("/home/claude/deploy/assets/js/vecom.js")
q = DATEI.read_text(encoding="utf-8")

# Fuellmenge plus Glas/Flasche plus Anteil Umkarton. Schaetzwerte,
# bis echte Wiegewerte vorliegen — siehe VERSAND.md.
KG = {
    "olio-noc": 0.95, "olio-bia": 0.55, "aceto": 0.95,
    "marm-lim": 0.62, "marm-ora": 0.62, "pistacchio": 0.42,
    "miele": 0.50, "mandorle": 0.30, "olive-verdi": 0.60,
    "capperi": 0.28, "pomodori": 0.55, "pesto": 0.40,
    "sale": 0.56, "origano": 0.06, "box": 2.60,
}

fehlt = []
for pid, kg in KG.items():
    muster = re.compile(r'(\{id:"' + re.escape(pid) + r'",.*?unit:"[a-zA-Z]+")')
    neu, n = muster.subn(lambda m: m.group(1) + f', kg:{kg}', q, count=1)
    if n == 0:
        fehlt.append(pid)
    q = neu
if fehlt:
    sys.exit("Produkt nicht gefunden: " + ", ".join(fehlt))

# ---- Rechnung ------------------------------------------------------
alt_ship = '''function shipCost(){
  const sub = subtotal();
  if(!sub) return 0;
  const free = {DE:59, AT:89, CH:Infinity}[state.order.land];
  const base = {DE:4.90, AT:8.90, CH:14.90}[state.order.land];
  let c = sub >= free ? 0 : base;
  if(state.order.versand === "express") c += 6.00;
  return c;
}'''

neu_ship = '''/* Versandstaffel: ein Paket fasst 10 kg und kostet 14,95 €.
   Ab 199 € Warenwert faellt das erste Paket weg — aber nur, solange
   die Bestellung in dieses eine Paket passt. Schwerere Bestellungen
   zahlen jedes weitere Paket. */
const VERSAND_PREIS = 14.95;   /* je Paket */
const VERSAND_FREI  = 199;     /* Warenwert, ab dem ein Paket frei ist */
const PAKET_KG      = 10;      /* Hoechstgewicht je Paket */

function shipWeight(){
  return state.cart.reduce((n,l)=>{
    const p = PROD.find(x=>x.id === l.id);
    return n + l.qty * (p && p.kg ? p.kg : 0.5);
  }, 0);
}
function shipPakete(){ return Math.max(1, Math.ceil(shipWeight() / PAKET_KG)); }
function shipFrei(){
  return subtotal() >= VERSAND_FREI
      && shipWeight() <= PAKET_KG
      && state.order.land !== "CH";
}
function shipCost(){
  if(!subtotal()) return 0;
  let c = shipFrei() ? 0 : shipPakete() * VERSAND_PREIS;
  if(state.order.versand === "express") c += 6.00;
  return c;
}'''

if alt_ship not in q:
    sys.exit("shipCost nicht gefunden")
q = q.replace(alt_ship, neu_ship)

# ---- Fortschrittsleiste im Warenkorb -------------------------------
alt_bar = '''  const sub = subtotal(), free = {DE:59, AT:89, CH:Infinity}[state.order.land];
  const rest = free - sub;
  $("#shipbar").innerHTML = (state.order.land === "CH")
    ? `Schweiz: Versand 14,90 € zzgl. Einfuhrabgaben.`
    : (rest > 0
      ? `Noch <b>${eur(rest)}</b> bis zum kostenfreien Versand.
         <div class="shipbar__track"><div class="shipbar__fill" style="width:${Math.min(100, sub/free*100)}%"></div></div>`
      : `Versandkostenfrei — erreicht.
         <div class="shipbar__track"><div class="shipbar__fill" style="width:100%"></div></div>`);'''

neu_bar = '''  const sub = subtotal();
  const kg  = shipWeight();
  const rest = VERSAND_FREI - sub;
  const balken = p => `<div class="shipbar__track"><div class="shipbar__fill" style="width:${p}%"></div></div>`;
  $("#shipbar").innerHTML = (state.order.land === "CH")
    ? `Schweiz: ${eur(VERSAND_PREIS)} je Paket bis ${PAKET_KG} kg, zzgl. Einfuhrabgaben.`
    : (rest > 0
      ? `Noch <b>${eur(rest)}</b> bis zum kostenfreien Versand.` + balken(Math.min(100, sub / VERSAND_FREI * 100))
      : (kg > PAKET_KG
        ? `Warenwert erreicht — aber ${kg.toFixed(1)} kg passen nicht in ein Paket.
           ${shipPakete()} Pakete à ${eur(VERSAND_PREIS)}.` + balken(100)
        : `Versandkostenfrei — erreicht.` + balken(100)));'''

if alt_bar not in q:
    sys.exit("Fortschrittsleiste nicht gefunden")
q = q.replace(alt_bar, neu_bar)

# ---- Versandarten in der Kasse -------------------------------------
alt_opt = '''  const l = state.order.land, sub = subtotal();
  const free = {DE:59, AT:89, CH:Infinity}[l];
  const base = {DE:4.90, AT:8.90, CH:14.90}[l];
  const std  = sub >= free ? 0 : base;
  return [
    {id:"standard", t:"Standardversand DHL GoGreen", s:"Zustellung in 1–2 Werktagen", p:std},'''

neu_opt = '''  const n = shipPakete();
  const std = shipFrei() ? 0 : n * VERSAND_PREIS;
  const hinweis = n > 1
    ? `Zustellung in 1–2 Werktagen · ${n} Pakete à ${eur(VERSAND_PREIS)}`
    : "Zustellung in 1–2 Werktagen";
  return [
    {id:"standard", t:"Standardversand DHL GoGreen", s:hinweis, p:std},'''

if alt_opt not in q:
    sys.exit("Versandarten nicht gefunden")
q = q.replace(alt_opt, neu_opt)

DATEI.write_text(q, encoding="utf-8")
print("Gewichte eingetragen:", len(KG))
print("Versandrechnung, Fortschrittsleiste und Versandarten umgestellt.")
