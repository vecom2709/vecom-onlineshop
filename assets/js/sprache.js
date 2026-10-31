/* ============================================================
   Sprachumschaltung Deutsch / Italienisch
   ------------------------------------------------------------
   Kein zweiter Seitenbaum: die Seiten bleiben auf Deutsch und
   werden im Browser umgeschrieben. Das Wörterbuch liegt in vier
   Teilen und wird erst geladen, wenn jemand auf IT stellt.

   Grenzen und Erweiterung stehen in SPRACHEN.md.
   ============================================================ */
(() => {
  "use strict";

  const SPEICHER = "vecom-sprache";
  const TEILE = ["sprache-it.js", "sprache-it-2.js", "sprache-it-3.js", "sprache-it-4.js"];
  const BASIS = (document.currentScript?.src || "assets/js/sprache.js")
                  .replace(/[^/]+$/, "");

  let woerter = null;        /* deutsch -> italienisch, gefüllt beim ersten IT */
  let laeuft  = false;       /* schützt den Beobachter vor sich selbst */

  /* ---------- Wörterbuch nachladen ---------- */
  const laden = () => Promise.all(TEILE.map(t => new Promise(fertig => {
    const s = document.createElement("script");
    s.src = BASIS + t;
    s.onload = s.onerror = fertig;     /* ein fehlender Teil darf nicht blockieren */
    document.head.appendChild(s);
  }))).then(() => {
    woerter = Object.assign({}, ...(window.VECOM_IT || []));
    return woerter;
  });

  /* ---------- Welche Knoten dürfen ersetzt werden ---------- */
  /* Ganze Elemente nur dort, wo kein fremdes Element darin steckt.
     Ein <li> mit einem <p> darin darf nicht über textContent laufen:
     das <p> wäre weg und die Liste um einen Eintrag kürzer. */
  const GANZ = "p, dd, dt, h1, h2, h3, h4, figcaption, li, td, th, button, a, label, "
             + "summary, option, legend, span, strong, em, small, blockquote";

  const ersetzbar = el => {
    for (const k of el.children) if (k.tagName !== "SPAN" && k.tagName !== "B"
        && k.tagName !== "I" && k.tagName !== "EM" && k.tagName !== "STRONG") return false;
    return true;
  };

  /* Sätze mit eingebauten Zahlen kann ein festes Wörterbuch nicht
     treffen — Beträge, Gewichte und Ländercodes wechseln. Dafür
     dieser kleine Satz Muster. Reihenfolge zählt: das erste, das
     greift, gewinnt. */
  const MUSTER = [
    [/^Noch (.+?) bis zum kostenfreien Versand\.$/,
     (_, b) => `Mancano ${b} alla spedizione gratuita.`],
    [/^Versandkostenfrei — erreicht\.$/,
     () => "Spedizione gratuita raggiunta."],
    [/^Warenwert erreicht — aber ([\d,.]+) kg passen nicht in ein Paket\. (\d+) Pakete à (.+?)\.$/,
     (_, kg, n, pr) => `Importo raggiunto, ma ${kg} kg non stanno in un collo. ${n} colli da ${pr}.`],
    /* Der Betrag steht in einem <b>, der Satz zerfällt dadurch in zwei
       Textknoten. Beide Hälften einzeln, sie ergeben zusammen wieder
       einen Satz: „Mancano 174,10 € alla spedizione gratuita." */
    [/^Noch$/, () => "Mancano"],
    [/^bis zum kostenfreien Versand\.$/, () => "alla spedizione gratuita."],
    [/^Versand \((DE|AT|CH)\)$/, (_, l) => `Spedizione (${l})`],
    [/^Schweiz: (.+?) je Paket bis (\d+) kg, zzgl\. Einfuhrabgaben\.$/,
     (_, p, kg) => `Svizzera: ${p} per collo fino a ${kg} kg, oltre ai diritti d’importazione.`],
    [/^inkl\. ([\d,]+) % MwSt\. \(Lebensmittel\) · Lieferzeit 1–2 Werktage$/,
     (_, s) => `IVA ${s} % inclusa (alimentari) · Consegna in 1–2 giorni lavorativi`],
    [/^Zustellung in 1–2 Werktagen · (\d+) Pakete à (.+)$/,
     (_, n, p) => `Consegna in 1–2 giorni lavorativi · ${n} colli da ${p}`],
    /* Meldung nach dem Hineinlegen: davor steht der Produktname, der
       selbst schon übersetzt wurde. */
    [/^(.+) liegt im Warenkorb\.$/, (_, p) => `${woerter[p] || p} è nel carrello.`],
    [/^(\d+) (Produkte|Erzeugnisse)$/, (_, n) => `${n} prodotti`],
    [/^(\d+) Erzeugnisse? im Sortiment$/, (_, n) => `${n} prodotti in assortimento`],
    [/^Schritt (\d+) von (\d+)$/, (_, a, b) => `Passo ${a} di ${b}`]
  ];

  const uebersetze = roh => {
    if (!roh) return null;
    const glatt = roh.replace(/\s+/g, " ").trim();   /* mehrzeilige Absätze */
    if (!glatt) return null;
    const t = woerter[glatt];
    if (t && t !== glatt) return t;
    for (const [m, baue] of MUSTER) {
      const tr = glatt.match(m);
      if (tr) return baue(...tr);
    }
    return null;
  };

  /* ---------- Eine Umgebung umschreiben ---------- */
  function umschreiben(wurzel) {
    if (!woerter) return;

    /* Attribute zuerst — sie hängen nicht an der Textstruktur. */
    wurzel.querySelectorAll("[alt],[title],[placeholder],[aria-label]").forEach(el => {
      for (const a of ["alt", "title", "placeholder", "aria-label"]) {
        const v = el.getAttribute(a);
        const t = uebersetze(v);
        if (t) {
          if (!el.dataset["de" + a.replace(/-/g, "")]) el.dataset["de" + a.replace(/-/g, "")] = v;
          el.setAttribute(a, t);
        }
      }
    });

    /* Dann reine Textelemente. */
    wurzel.querySelectorAll(GANZ).forEach(el => {
      if (el.closest("script,style,svg,code,pre")) return;
      if (!ersetzbar(el)) return;
      const t = uebersetze(el.textContent);
      if (t) {
        if (el.dataset.deText === undefined) el.dataset.deText = el.textContent;
        el.textContent = t;
      }
    });

    /* Zuletzt freistehende Textknoten, die in keinem der obigen sitzen. */
    const lauf = document.createTreeWalker(wurzel, NodeFilter.SHOW_TEXT, {
      acceptNode: n => (n.parentElement && !n.parentElement.closest("script,style,svg,code,pre")
                        && n.nodeValue.trim().length > 1)
                       ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT
    });
    const knoten = [];
    while (lauf.nextNode()) knoten.push(lauf.currentNode);
    knoten.forEach(n => {
      const t = uebersetze(n.nodeValue);
      if (t) n.nodeValue = n.nodeValue.replace(n.nodeValue.trim(), t);
    });
  }

  /* ---------- Zurück auf Deutsch ---------- */
  function zurueck() {
    document.querySelectorAll("[data-de-text]").forEach(el => {
      el.textContent = el.dataset.deText;
      delete el.dataset.deText;
    });
    document.querySelectorAll("[data-dealt],[data-detitle],[data-deplaceholder],[data-dearialabel]")
      .forEach(el => {
        for (const [d, a] of [["dealt", "alt"], ["detitle", "title"],
                              ["deplaceholder", "placeholder"], ["dearialabel", "aria-label"]]) {
          if (el.dataset[d] !== undefined) { el.setAttribute(a, el.dataset[d]); delete el.dataset[d]; }
        }
      });
  }

  /* ---------- Nachgeladene Inhalte mitnehmen ---------- */
  /* Der Warenkorb und die Kasse bauen ihre Inhalte selbst. Der
     Beobachter muss sich dabei selbst stumm schalten, sonst löst
     seine eigene Änderung ihn wieder aus und die Seite steht. */
  const beobachter = new MutationObserver(aenderungen => {
    if (laeuft || !woerter) return;
    laeuft = true;
    try {
      /* Nicht nur die neuen Elemente: wer innerHTML setzt, erzeugt auch
         reine Textknoten, und die hätten kein Element zum Umschreiben.
         Darum das geänderte Elternelement nehmen — doppelte Ziele
         fallen über das Set weg. */
      const ziele = new Set();
      for (const a of aenderungen) {
        const z = a.target.nodeType === 1 ? a.target : a.target.parentElement;
        if (z) ziele.add(z);
      }
      ziele.forEach(z => umschreiben(z));
    } finally {
      requestAnimationFrame(() => { laeuft = false; });
    }
  });

  /* ---------- Umschalten ---------- */
  async function setzen(sprache, merken = true) {
    const html = document.documentElement;
    if (sprache === "it") {
      if (!woerter) {
        waehler?.classList.add("laedt");
        await laden();
        waehler?.classList.remove("laedt");
      }
      laeuft = true;
      umschreiben(document.body);
      requestAnimationFrame(() => { laeuft = false; });
      html.setAttribute("lang", "it");
      beobachter.observe(document.body, { childList: true, subtree: true });
    } else {
      beobachter.disconnect();
      laeuft = true;
      zurueck();
      requestAnimationFrame(() => { laeuft = false; });
      html.setAttribute("lang", "de");
    }
    if (merken) { try { localStorage.setItem(SPEICHER, sprache); } catch (e) {} }
    waehler?.querySelectorAll("[data-sprache]").forEach(b =>
      b.setAttribute("aria-pressed", b.dataset.sprache === sprache ? "true" : "false"));
  }

  /* ---------- Wähler in die Menüleiste ---------- */
  let waehler = null;
  function bauen() {
    const werkzeuge = document.querySelector(".tools");
    if (!werkzeuge || document.querySelector(".sprachwahl")) return;
    waehler = document.createElement("div");
    waehler.className = "sprachwahl";
    waehler.setAttribute("role", "group");
    waehler.setAttribute("aria-label", "Sprache wählen / Scegli la lingua");
    waehler.innerHTML =
        '<button type="button" data-sprache="de" lang="de" aria-pressed="true"'
      + ' title="Deutsch">DE</button>'
      + '<span class="sprachwahl__strich" aria-hidden="true"></span>'
      + '<button type="button" data-sprache="it" lang="it" aria-pressed="false"'
      + ' title="Italiano">IT</button>';
    werkzeuge.insertBefore(waehler, werkzeuge.firstChild);
    waehler.addEventListener("click", e => {
      const b = e.target.closest("[data-sprache]");
      if (b) setzen(b.dataset.sprache);
    });
  }

  function start() {
    bauen();
    let gemerkt = null;
    try { gemerkt = localStorage.getItem(SPEICHER); } catch (e) {}
    if (gemerkt === "it") setzen("it", false);
  }

  if (document.readyState === "loading")
    document.addEventListener("DOMContentLoaded", start);
  else start();
})();
