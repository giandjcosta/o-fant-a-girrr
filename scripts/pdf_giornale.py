#!/usr/bin/env python3
"""PDF settimanale in stile giornale sportivo ("O Giornale del Girrr").

Uso:  python3 scripts/pdf_giornale.py [testi.json] [uscita.pdf]

Usa gli stessi dati e le stesse chiavi di testi.json di pdf_settimana.py, piu':
  occhiello, titolone, sommario, numero {valore, testo}, personaggio
Se una chiave manca, quella parte semplicemente non compare.
"""
import html
import json
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pdf_settimana import D, cap, classifica, esc, giocata, premi, pt  # noqa: E402
import toto_quote as _tq  # noqa: E402  (forza delle rose, per le pagelle)

ROOT = Path(__file__).resolve().parent.parent
GIORNI = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"]
MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"]
TEMI = {
    # Il Giornale ha un solo aspetto ufficiale.
    # carta, inchiostro, accento, grigio, fascia, testo fascia, font titoli, peso, font testata, peso testata, dimensione titolo, dimensione testata
    "classico": ("#f3eee1", "#16130e", "#c8102e", "#6a6254", "#c8102e", "#ffffff", "'Inter Display','Inter',sans-serif", 900, "'DejaVu Serif',serif", 700, "35pt", "43pt"),
    # Edizione speciale «Notte Tropicale» / Vice City: SOLO il n. 8 (Gianluca, 24 novembre 2026). Dal n. 9 il Giornale torna classico, senza menzioni a Vice City.
    # Carta «Tramonto Miami» dal rosa alla pesca. Colori di Miami in punti diversi, mai tutti in una sfumatura (Gianluca, 24 novembre):
    # rosa neon sotto la testata, fascia turchese, striscia del tramonto rosa-arancio in fondo, linee arancio, un tocco di viola nei titoletti.
    # Niente bagliori né ombre: alcuni lettori PDF li mostrano come blocchi pieni sopra la testata. Si sceglie con --tema tropicale.
    "tropicale": ("linear-gradient(180deg,#ffd0e2 0%,#ffd9cc 50%,#ffe2c2 100%)", "#2a1030", "#d42a74", "#6f5480", "#d42a74", "#ffffff", "'Inter Display','Inter',sans-serif", 900, "'DejaVu Serif',serif", 700, "35pt", "43pt"),
    # Prova Inverno (Claude, 30/11): Winter, Christmas, New Year
    "inverno": ("linear-gradient(180deg,#f2f7fc 0%,#e3eef8 60%,#d6e6f4 100%)", "#111b38", "#1d4f91", "#5b6b85", "#111b38", "#ffffff", "'Inter Display','Inter',sans-serif", 900, "'DejaVu Serif',serif", 700, "35pt", "43pt"),
    "natale": ("linear-gradient(180deg,#fbf6ea 0%,#f5eedc 100%)", "#14281f", "#b5162b", "#5f6b5f", "#1f654d", "#ffffff", "'Inter Display','Inter',sans-serif", 900, "'DejaVu Serif',serif", 700, "35pt", "43pt"),
    "capodanno": ("linear-gradient(180deg,#f8f3e8 0%,#efe8f4 100%)", "#1a1633", "#5b4bb0", "#6b6480", "#302d59", "#f3e9d5", "'Inter Display','Inter',sans-serif", 900, "'DejaVu Serif',serif", 700, "35pt", "43pt"),
}
SPECIALI = {
    "inverno": (".pg:before{background:radial-gradient(rgba(29,79,145,.07) .5mm,transparent .55mm) 0 0/5mm 5mm}"
                ".pg:after{content:\"\";position:absolute;left:0;right:0;bottom:0;height:3mm;background:linear-gradient(90deg,#9ccbea,#d6b66f,#9ccbea);pointer-events:none}"
                ".mast{border-bottom-color:#d6b66f}.bar,.box,.tab,.som,.spb{border-color:#9ccbea}.mini,.tit em{color:#1d4f91}.txt:first-letter{color:#b08a3a}.box h3 b,.tab h2 b{color:#b08a3a}"
                ".tag{background:linear-gradient(90deg,#111b38,#1d2d55)!important;color:#edf5fc}",
                '<div class="neon"><b class="s1">❄ Winter</b><b class="s2">Edition</b></div>',
                "Il settimanale sportivo della lega O Fant A Girrr · Winter Edition"),
    "natale": (".pg:before{background:radial-gradient(rgba(181,22,43,.06) .45mm,transparent .5mm) 0 0/6mm 6mm}"
               ".pg:after{content:\"\";position:absolute;left:0;right:0;bottom:0;height:3mm;background:repeating-linear-gradient(90deg,#b5162b 0 8mm,#1f654d 8mm 16mm,#d5b66e 16mm 18mm);pointer-events:none}"
               ".mast{border-bottom-color:#b5162b}.bar,.box,.tab,.som,.spb{border-color:#d5b66e}.mini,.tit em{color:#1f654d}.txt:first-letter{color:#b5162b}.box h3 b,.tab h2 b{color:#1f654d}"
               ".tag{background:linear-gradient(90deg,#1f654d,#174f3c)!important;color:#fbf6ea}",
               '<div class="neon nat"><b class="s1">Christmas</b><b class="s2">Edition ★</b></div>',
               "Il settimanale sportivo della lega O Fant A Girrr · Buone feste dal Girrr"),
    "capodanno": (".pg:before{background:radial-gradient(rgba(91,75,176,.07) .4mm,transparent .45mm) 0 0/4mm 4mm}"
                  ".pg:after{content:\"\";position:absolute;left:0;right:0;bottom:0;height:3mm;background:linear-gradient(90deg,#302d59,#7968b7,#d8b96e,#7968b7,#302d59);pointer-events:none}"
                  ".mast{border-bottom-color:#d8b96e}.bar,.box,.tab,.som,.spb{border-color:#c9b2e6}.mini,.tit em{color:#5b4bb0}.txt:first-letter{color:#b08a3a}.box h3 b,.tab h2 b{color:#5b4bb0}"
                  ".tag{background:linear-gradient(90deg,#302d59,#5b4bb0)!important;color:#f3e9d5}",
                  '<div class="neon"><b class="s1">New Year</b><b class="s2">2027 ✦</b></div>',
                  "Il settimanale sportivo della lega O Fant A Girrr · Benvenuto 2027"),
}
NEON_SERIF = (".mt .s{background:var(--band)!important;color:var(--bandink)!important}.st.s{color:var(--bandink)!important}"
              ".neon{position:absolute;left:50%;top:-1.2mm;transform:translateX(-50%);white-space:nowrap;text-align:center;line-height:1;font-family:'DejaVu Serif',serif;font-weight:700;letter-spacing:.12em;text-transform:uppercase}"
              ".neon b{display:inline;font-size:7.5pt;color:var(--red)}.neon b+b{margin-left:.5em}.mast h1{margin-top:2.2mm}"
              ".neon.nat{font-family:'Lobster','DejaVu Serif',serif;font-weight:400;letter-spacing:.02em;text-transform:none;top:-.6mm}.neon.nat b{font-size:10pt;color:#b5162b}.neon.nat b+b{color:#1f654d}")

CSS_TROPICALE = (".pg:before{background:radial-gradient(rgba(90,30,90,.045) .35mm,transparent .4mm) 0 0/1.6mm 1.6mm}"
                 ".pg:after{content:\"\";position:absolute;left:0;right:0;bottom:0;height:3.2mm;background:linear-gradient(90deg,#ff4f93,#ff8a3d);pointer-events:none}"
                 ".mast{border-bottom-color:#ff4f93}.bar,.box,.tab,.som,.spb{border-color:#ff8a3d}"
                 ".mini,.tit em{color:#c4521c}.txt:first-letter{color:#7436c9}.box h3 b,.tab h2 b{color:#7436c9}"
                 ".tag{background:linear-gradient(90deg,#12a8c4,#36d6e8)!important;color:#0b3566}"
                 ".mt .s{background:#d42a74;color:#ffffff}.st.s{color:#ffffff}"
                 # insegna «Speciale Vice City» in azzurro neon (Gianluca, 24 novembre): contorni pieni, senza sfocature
                 ".neon{position:absolute;right:13mm;top:50%;transform:translateY(-50%) rotate(-8deg);text-align:center;line-height:.95;font-family:'Lobster','DejaVu Serif',serif;font-weight:400}"
                 ".neon b{display:block;font-weight:400;color:#2fe0f5;-webkit-text-stroke:.55pt #0b3566;text-shadow:.6mm .6mm 0 #ff5c9d}"
                 ".neon .s1{font-size:13pt;letter-spacing:.02em}.neon .s2{font-size:20pt}")


def css_tema(nome):
    c = TEMI.get(nome, TEMI["classico"])
    if nome == "tropicale":
        f = Path(__file__).resolve().parent / "font" / "Lobster-Regular.ttf"
        lob = ("@font-face{font-family:'Lobster';src:url(data:font/ttf;base64," + _b64.b64encode(f.read_bytes()).decode() + ") format('truetype')}") if f.exists() else ""
        return lob + (f":root{{--paper:{c[0]};--ink:{c[1]};--rule:#ff8a3d;--red:{c[2]};--mute:{c[3]};--band:{c[4]};--bandink:{c[5]};"
                f"--hd:{c[6]};--hw:{c[7]};--mh:{c[8]};--mhw:{c[9]};--tz:{c[10]};--mz:{c[11]};--soft:#ffc94a88}}" + CSS_TROPICALE)
    if nome in SPECIALI:
        f = Path(__file__).resolve().parent / "font" / "Lobster-Regular.ttf"
        lob = ("@font-face{font-family:'Lobster';src:url(data:font/ttf;base64," + _b64.b64encode(f.read_bytes()).decode() + ") format('truetype')}") if f.exists() else ""
        return lob + (f":root{{--paper:{c[0]};--ink:{c[1]};--rule:{c[1]};--red:{c[2]};--mute:{c[3]};--band:{c[4]};--bandink:{c[5]};"
                f"--hd:{c[6]};--hw:{c[7]};--mh:{c[8]};--mhw:{c[9]};--tz:{c[10]};--mz:{c[11]};--soft:{c[3]}66}}" + SPECIALI[nome][0] + NEON_SERIF)
    return (f":root{{--paper:{c[0]};--ink:{c[1]};--rule:{c[1]};--red:{c[2]};--mute:{c[3]};--band:{c[4]};--bandink:{c[5]};"
            f"--hd:{c[6]};--hw:{c[7]};--mh:{c[8]};--mhw:{c[9]};--tz:{c[10]};--mz:{c[11]};--soft:{c[3]}66{";--ts:.15pt" if nome == "verde" else ""}}}")


EDIZIONI_INVERNO = {10: "inverno", 11: "inverno", 12: "natale", 13: "capodanno"}   # stagione 2026/27

RUOLO = {"P": "Portiere", "D": "Difensore", "C": "Centrocampista", "A": "Attaccante"}

import base64 as _b64
from pathlib import Path as _P

_ASSETS = _P(__file__).resolve().parent.parent / "assets" / "loghi"
SPONSOR = ["sponsor-birra-contropiede", "sponsor-pizzeria-fuorigioco", "sponsor-bomber-gym-club", "sponsor-amaro-del-mister",
           "sponsor-la-camiseta", "sponsor-turbo-werkstatt", "sponsor-banque-premier-but", "sponsor-tubarao-credito-facil", "sponsor-wegwezen-reizen", "sponsor-pixelbay-electronics", "sponsor-velox-sportswear"]
SPONSOR_MEDICO = "sponsor-ouchguard-injury-insurance"   # fisso sotto il bollettino medico, fuori dalla rotazione


def scegli_sponsor(n, quanti=2):
    """Sponsor del numero N: `quanti` diversi tra loro, scelti a caso e mai tra quelli del numero prima.
    Salvati in riepiloghi/sponsor.json come liste di indici (un vecchio valore singolo vale come lista di uno)."""
    import json
    import random
    f = _P(__file__).resolve().parent.parent / "riepiloghi" / "sponsor.json"
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
    except Exception:
        d = {}
    uno = lambda v: v if isinstance(v, list) else [v]
    if str(n) in d:
        return [SPONSOR[i] for i in uno(d[str(n)])]
    prev = set(uno(d.get(str(n - 1), [])))
    pool = [k for k in range(len(SPONSOR)) if k not in prev]
    if len(pool) < quanti:
        pool = list(range(len(SPONSOR)))
    scelti = random.sample(pool, quanti)
    d[str(n)] = scelti
    try:
        f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    except OSError:
        pass
    return [SPONSOR[i] for i in scelti]


def logo_uri(nome):
    f = _ASSETS / f"{nome}.png"
    return "data:image/png;base64," + _b64.b64encode(f.read_bytes()).decode() if f.exists() else ""


CSS = """
@page { size: A4; margin: 0 }
*{box-sizing:border-box;margin:0;padding:0}
:root{--paper:#f3eee1;--ink:#16130e;--red:#c8102e;--mute:#6a6254;--rule:#16130e;--soft:var(--soft);--band:#c8102e;--bandink:#fff;--hd:'Inter Display','Inter',sans-serif;--hw:900;--mh:'DejaVu Serif',serif;--mhw:700;--tz:35pt;--tls:-.02em}
body{font-family:'Bitstream Charter','TeX Gyre Pagella','DejaVu Serif',serif;color:var(--ink);background:var(--paper);-webkit-print-color-adjust:exact;print-color-adjust:exact}
.pg{width:210mm;height:297mm;padding:9mm 11mm 10mm;position:relative;overflow:hidden;page-break-after:always;background:var(--paper)}
.pg:last-child{page-break-after:auto}
.pg:before{content:"";position:absolute;inset:0;background:radial-gradient(rgba(0,0,0,.035) .35mm,transparent .4mm) 0 0/1.6mm 1.6mm;pointer-events:none}
.hn{font-family:var(--hd);font-weight:700;text-transform:uppercase}
.bar{display:flex;justify-content:space-between;font-family:'Inter',sans-serif;font-size:7.4pt;font-weight:700;letter-spacing:.12em;text-transform:uppercase;border-bottom:.3mm solid var(--rule);padding-bottom:1.4mm}
.mast{text-align:center;padding:2.2mm 0 1.2mm;border-bottom:1.1mm solid var(--rule);position:relative}
.mast h1{font-family:var(--mh);font-weight:var(--mhw);font-size:calc(var(--mz,43pt) * .8);letter-spacing:var(--mls,-.01em);line-height:1.02}
.mast h1 span{color:var(--red)}
.mast .lg{position:absolute;top:50%;transform:translateY(-50%);height:11.5mm}
.spb{display:flex;align-items:center;justify-content:center;gap:5mm;margin-top:4mm;padding:2.4mm 0;border-top:.3mm solid var(--rule);border-bottom:.3mm solid var(--rule);font-family:'Inter',sans-serif;font-size:7.4pt;font-weight:800;letter-spacing:.18em;text-transform:uppercase}.spb img{height:14mm}
.tag{background:var(--band);color:var(--bandink);text-align:center;font-family:'Inter',sans-serif;font-size:7.8pt;font-weight:800;letter-spacing:.2em;text-transform:uppercase;padding:1.3mm 0;margin-top:1.4mm}
.mini{font-family:var(--hd);font-weight:700;text-transform:uppercase;font-size:8pt;letter-spacing:.14em;color:var(--red)}
.occ{margin-top:4.5mm}
.tit{font-family:var(--hd);font-weight:var(--hw);text-transform:uppercase;font-size:var(--tz);line-height:.96;letter-spacing:var(--tls);margin-top:1mm;-webkit-text-stroke:var(--ts,.6pt) currentColor}
.tit em{font-style:normal;color:var(--red)}
.som{font-style:italic;font-size:11.4pt;line-height:1.35;margin-top:2.4mm;color:var(--ink);opacity:.85;border-top:.3mm solid var(--rule);padding-top:2mm}
.g2{display:grid;grid-template-columns:1fr 56mm;gap:6mm;margin-top:3.5mm}
.txt{font-size:9.6pt;line-height:1.42;text-align:justify;hyphens:auto}
.txt:first-letter{float:left;font-family:'GFS Baskerville',serif;font-weight:700;font-size:34pt;line-height:.82;padding:.6mm 1.4mm 0 0;color:var(--red)}
.box{border-top:1.1mm solid var(--rule);border-bottom:.3mm solid var(--rule);padding:1.6mm 0 1.8mm;margin-bottom:3.4mm}
.box h3{font-family:var(--hd);font-weight:700;text-transform:uppercase;font-size:11.5pt;letter-spacing:.04em;margin-bottom:1.4mm}
.box h3 b{color:var(--red)}
.tab{border-top:1.1mm solid var(--rule);margin-top:4.2mm}
.tab h2{font-family:var(--hd);font-weight:700;text-transform:uppercase;font-size:17pt;letter-spacing:.01em;margin:1.6mm 0 1.4mm}
.tab h2 b{color:var(--red)}
.mt{display:grid;grid-template-columns:1fr 17mm 1fr;align-items:baseline;gap:1.5mm;padding:1.1mm 0 .2mm;border-top:.2mm solid var(--soft)}
.mt:first-of-type{border-top:0}
.mt .a{font-weight:700;font-size:10.4pt}
.mt .a.r{text-align:right}
.mt .a.l{color:var(--mute);font-weight:400}
.mt .s{text-align:center;font-family:var(--hd);font-weight:var(--hw);font-size:14pt;background:var(--ink);color:var(--paper);padding:0 0 .4mm;letter-spacing:.04em}
.mp{display:grid;grid-template-columns:1fr 17mm 1fr;font-size:7.4pt;color:var(--mute);font-family:'Inter',sans-serif}
.mp i{font-style:normal}.mp i:first-child{text-align:right}.mp i:last-child{text-align:left}
.cmm{font-style:italic;font-size:8.7pt;line-height:1.3;color:var(--ink);opacity:.85;margin:.6mm 0 1.2mm;padding-left:1mm;border-left:.7mm solid var(--red)}
.pal{list-style:none;font-size:8.6pt;line-height:1.28}
.pal li{padding:1mm 0;border-top:.2mm solid var(--soft)}
.pal li:first-child{border-top:0}
.pal b{display:block;font-family:var(--hd);text-transform:uppercase;font-size:7.8pt;letter-spacing:.1em;color:var(--red)}
.pal span{font-weight:700;font-size:9.4pt}
.big{-webkit-text-stroke:.8pt currentColor;font-family:var(--hd);font-weight:var(--hw);font-size:62pt;line-height:.9;color:var(--red);text-align:center;margin:1mm 0 1mm}
.bt{font-size:8.6pt;line-height:1.35;text-align:center}
.fig{margin:0 0 3.4mm}
.fig svg{width:100%;display:block;border:.3mm solid var(--rule)}
.fig p{font-size:7.2pt;color:var(--mute);margin-top:.8mm;font-style:italic}
table{width:100%;border-collapse:collapse;font-size:8.8pt}
th{font-family:'Inter',sans-serif;font-size:6.8pt;letter-spacing:.1em;text-transform:uppercase;text-align:center;padding:1mm .8mm;border-bottom:.5mm solid var(--rule);color:var(--red);font-weight:800}
td{padding:.95mm .8mm;border-bottom:.2mm solid var(--soft);text-align:center}
td:nth-child(2),th:nth-child(2){text-align:left}
td.p{font-family:var(--hd);font-weight:700;font-size:11pt}
td.pos{font-weight:700;color:var(--mute)}
tr.pod td:nth-child(2){font-weight:700}
tr.pod td.pos{color:var(--red)}
.tp{font-size:8.5pt;line-height:1.28;margin:.5mm 0}
.tp b{font-family:var(--hd);text-transform:uppercase;letter-spacing:.03em}
.tp i{color:var(--mute)}
.gm{display:grid;grid-template-columns:1fr 8mm 1fr;align-items:center;gap:1mm;font-size:9.6pt;font-weight:700;padding:1.1mm 0;border-bottom:.2mm solid var(--soft)}
.gm span:first-child{text-align:right}
.gm span:last-child{text-align:left}
.gm em{text-align:center}
.gm em{font-style:normal;font-family:'Inter',sans-serif;font-size:7.4pt;color:var(--red);font-weight:800;align-self:center}
.gr{font-family:var(--hd);font-weight:700;text-transform:uppercase;font-size:9pt;letter-spacing:.12em;color:var(--red);margin:1.8mm 0 .6mm}
.spm{display:flex;align-items:center;justify-content:flex-end;gap:3mm;margin-top:1.6mm;font-family:'Inter',sans-serif;font-size:6.6pt;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--mute)}.spm img{height:11mm}
.nt{font-size:7.6pt;color:var(--mute);margin-top:1.2mm;line-height:1.35;font-style:italic}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:6mm}
.st{font-family:'Inter',sans-serif;font-weight:800;font-size:6.8pt;letter-spacing:.06em;text-transform:uppercase;padding:.4mm 1.4mm;border:.3mm solid var(--rule)}
.st.s{background:var(--red);color:var(--paper);border-color:var(--red)}
.taglio{border:.5mm solid var(--rule);border-left:2.2mm solid var(--red);padding:3.2mm 4mm;margin-top:5mm;font-style:italic;font-size:10.8pt;line-height:1.4}
.taglio b{font-style:normal;font-family:var(--hd);text-transform:uppercase;font-size:8.2pt;letter-spacing:.14em;color:var(--red);display:block;margin-bottom:.8mm}
.foot{position:absolute;left:11mm;right:11mm;bottom:5mm;display:flex;justify-content:space-between;font-family:'Inter',sans-serif;font-size:7pt;color:var(--mute);border-top:.3mm solid var(--rule);padding-top:1.4mm}
.fin{font-size:9pt;line-height:1.4;margin-top:3mm}

.pgl{width:100%;border-collapse:collapse}
.pgl td{padding:1.15mm .8mm;vertical-align:middle}
.pgl td.v{width:15mm;text-align:center;font-family:var(--hd);font-weight:var(--hw);font-size:17pt;color:var(--red);-webkit-text-stroke:.5pt currentColor;white-space:nowrap}
.pgl td.v small{font-size:8pt;font-family:'Inter',sans-serif;-webkit-text-stroke:0;margin-left:.6mm}
.pgl td.sq{font-weight:700;font-size:10.2pt;text-align:left;white-space:nowrap}
.pgl td.sq i{display:block;font-style:normal;font-family:'Inter',sans-serif;font-weight:400;font-size:6.8pt;color:var(--mute)}
.pgl .pan{display:block;font-style:normal;font-size:7.4pt;color:var(--mute);margin-top:.5mm}
.pgl .pan b{color:var(--red);text-transform:uppercase;font-size:6.6pt;letter-spacing:.3pt}
.rimp{border:1.2pt solid var(--ink);padding:2.4mm 3.4mm;margin-top:2.6mm}
.rimp .rk{font-family:var(--hd);font-weight:var(--hw);font-size:8pt;text-transform:uppercase;letter-spacing:.6pt;color:var(--red)}
.rimp .rh{font-family:var(--hd);font-weight:var(--hw);font-size:13pt;margin:.4mm 0 1.2mm}
.rimp .rr{display:flex;gap:2.4mm;font-size:8.6pt;padding:.7mm 0;border-top:.4pt solid var(--soft)}
.rimp .rr b{min-width:26mm}
.rimp .rr em{margin-left:auto;font-style:normal;font-weight:700;color:var(--red);white-space:nowrap}
.pgl td.cm{font-style:italic;font-size:8.6pt;line-height:1.28;text-align:left;opacity:.9}
.pgl tr.top td.sq{color:var(--red)}
.social{background:#0f1419;color:#e7e9ea;border-radius:4mm;padding:3.2mm 4mm 3mm;font-family:'Inter',sans-serif;margin-top:2mm}
.social .sh{display:flex;justify-content:space-between;align-items:center;padding-bottom:2mm;border-bottom:.25mm solid #2f3336}
.social .sl{font-weight:900;font-size:14pt;letter-spacing:-.02em;color:#fff;display:flex;align-items:center;gap:1.6mm}
.social .sl i{display:inline-block;width:5mm;height:5mm;border-radius:1.4mm;background:linear-gradient(135deg,#ff5a36,#c8102e);position:relative}
.social .sl i:after{content:"";position:absolute;left:1.15mm;top:1.15mm;width:2.7mm;height:2.7mm;border-radius:50%;border:.55mm solid #fff;border-right-color:transparent;transform:rotate(30deg)}
.social .sh span{font-size:6.8pt;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#71767b}
.post{display:flex;gap:3mm;padding-top:2.6mm}
.av{flex:none;width:11mm;height:11mm;border-radius:50%;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:10pt}
.pb{flex:1;min-width:0}
.pn{display:flex;align-items:center;gap:1.4mm;font-size:9.6pt}
.pn b{color:#fff;font-weight:800}.pn span{color:#71767b;font-size:8.8pt}
.pt{font-size:11pt;line-height:1.35;margin:1mm 0 1.6mm;color:#e7e9ea}
.pq{font-size:7.6pt;color:#71767b;padding-bottom:1.8mm;border-bottom:.25mm solid #2f3336}.pq b{color:#e7e9ea}
.pm{display:flex;justify-content:space-between;color:#71767b;font-size:8pt;padding:1.8mm 2mm 0 0;max-width:120mm}
.pm span{display:flex;align-items:center;gap:1.2mm}
.merc66{border:.5mm solid var(--rule);border-left:2.2mm solid var(--red);padding:2mm 3.4mm 2.4mm;margin-top:3.4mm}.merc66 .bk{font-family:var(--hd);font-weight:700;text-transform:uppercase;font-size:8.2pt;letter-spacing:.16em;color:var(--red)}.merc66 p{font-size:9.4pt;line-height:1.38;margin:1mm 0 0}
.bufala{border:.5mm solid var(--rule);border-top:2.2mm solid var(--red);padding:2.6mm 4mm 3mm;margin-top:4mm;position:relative;background:rgba(200,16,46,.04)}
.bufala .bk{font-family:var(--hd);font-weight:700;text-transform:uppercase;font-size:8.2pt;letter-spacing:.16em;color:var(--red)}
.bufala .bh{font-family:var(--hd);font-weight:var(--hw);text-transform:uppercase;font-size:17pt;line-height:1;letter-spacing:-.01em;margin:1.2mm 0 1.6mm}
.bufala p{font-size:9.6pt;line-height:1.4;text-align:justify;hyphens:auto}
.bufala .bn{font-size:7pt;color:var(--mute);font-style:italic;margin-top:1.4mm;font-family:'Inter',sans-serif}
"""

PITCH = """<svg viewBox="0 0 100 62" xmlns="http://www.w3.org/2000/svg"><rect width="100" height="62" fill="#2f6b3a"/>
<g fill="none" stroke="#e9f2e5" stroke-width=".7"><rect x="4" y="4" width="92" height="54"/><line x1="50" y1="4" x2="50" y2="58"/><circle cx="50" cy="31" r="8"/>
<rect x="4" y="19" width="13" height="24"/><rect x="83" y="19" width="13" height="24"/><rect x="4" y="25" width="5" height="12"/><rect x="91" y="25" width="5" height="12"/></g>
<g fill="#c8102e"><circle cx="24" cy="31" r="2.1"/><circle cx="35" cy="18" r="2.1"/><circle cx="35" cy="44" r="2.1"/><circle cx="52" cy="25" r="2.1"/><circle cx="52" cy="38" r="2.1"/><circle cx="66" cy="31" r="2.1"/></g>
<g fill="#f3eee1"><circle cx="76" cy="22" r="2.1"/><circle cx="76" cy="40" r="2.1"/><circle cx="86" cy="31" r="2.1"/></g>
<path d="M66 31 C72 28 78 30 88 31" stroke="#ffd166" stroke-width=".9" fill="none" stroke-dasharray="1.8 1.4"/><circle cx="88.6" cy="31" r="1.5" fill="#fff" stroke="#111" stroke-width=".4"/></svg>"""


MODULI = {"3-4-3": (3, 4, 3), "3-5-2": (3, 5, 2), "4-3-3": (4, 3, 3), "4-4-2": (4, 4, 2), "4-5-1": (4, 5, 1), "5-3-2": (5, 3, 2), "5-4-1": (5, 4, 1)}


def maiuscole(x):
    """Prima lettera maiuscola a inizio testo e dopo ogni . ! ? (nei testi scritti a mano)."""
    if isinstance(x, str):
        x = re.sub(r"(^\s*|(?<!\s[A-Z])[.!?…]\s+)([a-zàèéìòù])", lambda m: m.group(1) + m.group(2).upper(), x)  # non dopo un'iniziale ("Martinez L. è")
        return x
    if isinstance(x, list):
        return [maiuscole(v) for v in x]
    if isinstance(x, dict):
        return {k: (v if k == "valore" else maiuscole(v)) for k, v in x.items()}
    return x


def voto_pagella(fp, atteso, esito=None, avversario=0.0, gol_vinti=None, gol_subiti=None):
    """Voto della settimana (regola di Gianluca, 1° dicembre 2026, dal Giornale n. 10; i numeri già usciti non cambiano).
    Base: 6 + (punti - attesi) / 5, un voto ogni 5 punti. Poi:
    - risultato: vittoria +1, pareggio 0, sconfitta -1;
    - avversario (da -1 a +1, vedi forza_avversario): conta fino a ±0,5 secondo la distanza in classifica prima della giornata;
      casi speciali ±1: l'ultima che batte la prima, la prima che perde con l'ultima;
    - chi vince ha almeno 6, tranne la vittoria «brutta» 1-0 (il minimo per segnare il primo gol), che resta al voto della base.
    Passi da mezzo punto, tra 3 e 10. Senza esito (giornate senza partita) vale solo la base."""
    v = 6 + (fp - atteso) / 5
    if esito is not None:
        v += {"V": 1.0, "P": 0.0, "S": -1.0}[esito]
        if abs(avversario) >= 1:
            v += avversario
        else:
            v += 0.5 * avversario
        if esito == "V" and not (gol_vinti == 1 and gol_subiti == 0):
            v = max(v, 6.0)
    return max(3, min(10, round(v * 2) / 2))


def forza_avversario(esito, mia_pos, sua_pos, n):
    """-1..+1. Vittoria contro una squadra più in alto in classifica = positivo; sconfitta contro una più in basso = negativo.
    ±1 solo per i casi speciali (ultima che batte la prima, prima che perde con l'ultima); altrimenti sotto 1 (poi vale la metà)."""
    if n < 3 or mia_pos is None or sua_pos is None:
        return 0.0
    if esito == "V" and mia_pos == n and sua_pos == 1:
        return 1.0
    if esito == "S" and mia_pos == 1 and sua_pos == n:
        return -1.0
    gap = (mia_pos - sua_pos) / (n - 1)   # >0: l'avversario era più in alto
    if esito == "V":
        return max(0.0, gap)
    if esito == "S":
        return min(0.0, gap)
    return 0.0


def commento_pagella(delta):
    if delta >= 12:
        return "Serata da incorniciare: la rosa ha dato molto più del previsto."
    if delta >= 5:
        return "Sopra le attese, la rosa ha reso più di quanto si pensasse."
    if delta > -5:
        return "In linea con quello che prometteva la rosa."
    if delta > -12:
        return "Sotto le attese: la rosa poteva dare qualcosa in più."
    return "Giornata da dimenticare: la rosa valeva molto di più."


def pagelle(ult, gioc):
    """[(squadra, fantapunti, atteso, voto, freccia)] ordinate per voto. La freccia confronta con la giornata prima."""
    pri = _tq.prior_squadre(D)

    def classifica_prima(k):
        """Posizione di ogni squadra in classifica prima della giornata gioc[k] (punti, differenza gol, punteggio totale)."""
        t = {}
        for g in gioc[:k]:
            for casa, pc, pf, fuori, ris in g["m"]:
                gc, gf = (int(x) for x in ris.split("-"))
                for sq, mio, suo, fp in ((casa, gc, gf, pc), (fuori, gf, gc, pf)):
                    r = t.setdefault(sq, [0, 0, 0.0])
                    r[0] += 3 if mio > suo else 1 if mio == suo else 0
                    r[1] += mio - suo
                    r[2] += fp
        ordine = sorted(t, key=lambda q: (-t[q][0], -t[q][1], -t[q][2]))
        return {q: i + 1 for i, q in enumerate(ordine)}

    def voti_di(k):
        """{squadra: (fantapunti, voto)} della giornata gioc[k], con risultato e avversario."""
        pos = classifica_prima(k)
        n = len(pos)
        out = {}
        for casa, pc, pf, fuori, ris in gioc[k]["m"]:
            gc, gf = (int(x) for x in ris.split("-"))
            for sq, avv, mio, suo, fp in ((casa, fuori, gc, gf, pc), (fuori, casa, gf, gc, pf)):
                esito = "V" if mio > suo else "P" if mio == suo else "S"
                forza = forza_avversario(esito, pos.get(sq), pos.get(avv), n)
                out[sq] = (fp, voto_pagella(fp, pri.get(sq, 72.0), esito, forza, mio, suo))
        return out

    k_ora = len(gioc) - 1
    ora = voti_di(k_ora)
    prec = voti_di(k_ora - 1) if k_ora > 0 else {}
    righe = []
    for sq, (fp, v) in ora.items():
        att = pri.get(sq, 72.0)
        fr = ""
        if sq in prec:
            vp = prec[sq][1]
            fr = "su" if v > vp else "giu" if v < vp else "uguale"
        righe.append((sq, fp, att, v, fr))
    righe.sort(key=lambda r: (-r[3], -(r[1] - r[2])))
    return righe


def ora_uscita(giornata):
    """Quando esce il Giornale: 20 minuti dopo che Leghe ha calcolato la giornata (e non prima dell'ultimo voto di Serie A).
    Si legge da data.json (calcTs / votiTs, chiave = giornata di Serie A); se mancano, vale l'ora attuale."""
    adesso = datetime.now(ZoneInfo("Europe/Rome"))
    try:
        sa = str(giornata["sa"])  # giornata None -> eccezione -> ora attuale
        ts = [datetime.fromisoformat(D[k][sa].replace("Z", "+00:00")) for k in ("calcTs", "votiTs") if D.get(k, {}).get(sa)]
        if ts:
            return (max(ts) + timedelta(minutes=20)).astimezone(ZoneInfo("Europe/Rome"))
    except Exception:  # noqa: BLE001
        pass
    return adesso


def formazioni_schierate(g):
    """Formazioni schierate della giornata di Serie A g: {squadra: {tit:[id], pan:[id]}}.
    Le legge da formazioni.json (o dal file indicato in GIRRR_FORMAZIONI): {"6": {"Squadra": {"tit": [id...], "pan": [id...]}}}"""
    import os
    f = Path(os.environ.get("GIRRR_FORMAZIONI") or ROOT / "formazioni.json")
    if not f.exists():
        return {}
    return json.loads(f.read_text(encoding="utf-8")).get(str(g), {})


def fv_override(g):
    """Fantavoti di Leghe che differiscono da quelli calcolati dai bonus pubblici (formazioni.json -> fv)."""
    import os
    f = Path(os.environ.get("GIRRR_FORMAZIONI") or ROOT / "formazioni.json")
    return json.loads(f.read_text(encoding="utf-8")).get("fv", {}).get(str(g), {}) if f.exists() else {}


def panchina(g):
    """{squadra: (punti_persi, [(fuori, fv_fuori, dentro, fv_dentro)])}: a parita' di ruolo, cosa sarebbe valso scambiare panchina e titolari."""
    voti = D.get("votes", {})
    out = {}
    for sq, fz in formazioni_schierate(g).items():
        ov = fv_override(g)

        def fv(i):
            if str(i) in ov:
                return ov[str(i)]
            x = voti.get(str(i), {}).get(str(g))
            return x["f"] if x and x.get("f") is not None else None
        def nome(i):
            return D["P"].get(str(i), {}).get("n", "?")
        def ruolo(i):
            return D["P"].get(str(i), {}).get("r", "?")
        scambi, tot = [], 0.0
        for r in ("P", "D", "C", "A"):
            tit = sorted([i for i in fz.get("tit", []) if ruolo(i) == r and fv(i) is not None], key=fv)  # senza voto: lo sostituisce in automatico la panchina
            pan = sorted([i for i in fz.get("pan", []) if ruolo(i) == r and fv(i) is not None], key=lambda i: -fv(i))
            for a, b in zip(tit, pan):
                if fv(b) > fv(a):
                    tot += fv(b) - fv(a)
                    scambi.append((nome(a), fv(a), nome(b), fv(b)))
        scambi.sort(key=lambda z: -(z[3] - z[1]))
        out[sq] = (tot, scambi)
    return out


def colore_squadra(nome):
    h = 0
    for ch in nome:
        h = (h * 31 + ord(ch)) % 360
    return f"hsl({h} 55% 42%)"


def sigla(nome):
    parole = [w for w in re.split(r"\s+", nome.strip()) if w]
    return (parole[0][0] + (parole[1][0] if len(parole) > 1 else parole[0][1:2])).upper()


def cifra(n):
    return f"{n/1000:.1f}".replace(".", ",") + " mila" if n >= 1000 else str(n)


def post_social(coro, n):
    """Il "coro della settimana": un post in stile social (inventato: la piattaforma si chiama Curva)."""
    import random
    r = random.Random(n * 7919)
    sq = coro.get("squadra", "")
    au = coro.get("autore") or {}  # personaggio della Curva al posto della squadra (Gianluca, 24 novembre 2026)
    nome = au.get("nome") or cap(sq)
    handle = au.get("handle") or "@" + re.sub(r"[^a-z0-9]+", "_", sq.lower()).strip("_")
    risposte = r.randint(12, 140)
    rilanci = r.randint(30, 600)
    applausi = rilanci * r.randint(3, 6) + r.randint(0, 99)
    viste = applausi * r.randint(9, 14)
    ora = f"{r.randint(9, 23)}:{r.randint(0, 59):02d}"
    ico = lambda d: f'<svg viewBox="0 0 24 24" width="3.6mm" height="3.6mm" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{d}</svg>'
    bolla = ico('<path d="M21 12a8 8 0 0 1-11.5 7.2L4 21l1.8-5.3A8 8 0 1 1 21 12z"/>')
    giro = ico('<path d="M17 2l4 4-4 4"/><path d="M3 11V9a3 3 0 0 1 3-3h15"/><path d="M7 22l-4-4 4-4"/><path d="M21 13v2a3 3 0 0 1-3 3H3"/>')
    cuore = ico('<path d="M12 21s-7.5-4.6-9.6-9.3C.9 8.2 3 5 6.2 5c1.9 0 3.2 1 3.8 2 .6-1 1.9-2 3.8-2C17 5 19.1 8.2 17.6 11.7 15.5 16.4 12 21 12 21z"/>')
    barre = ico('<path d="M4 20V10"/><path d="M10 20V4"/><path d="M16 20v-7"/><path d="M22 20H2"/>')
    testo = esc(coro.get("testo", "")).replace("\n", "<br>")
    return (
        '<div class="social"><div class="sh"><div class="sl"><i></i>Curva</div><span>Il coro della settimana</span></div>'
        f'<div class="post"><div class="av" style="background:{au.get("colore") or colore_squadra(sq)}">{esc(au.get("sigla") or sigla(sq))}</div><div class="pb">'
        f'<div class="pn"><b>{esc(nome)}</b>' + ('' if au else '<svg class="ver" viewBox="0 0 24 24" width="3.5mm" height="3.5mm"><circle cx="12" cy="12" r="11" fill="#1d9bf0"/><path d="M7 12.5l3.2 3.2L17 8.8" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>') +
        f'<span>{esc(handle)}</span></div><div class="pt">{testo}</div>'
        f'<div class="pq">{ora} · Curva per smartphone · <b>{cifra(viste)}</b> visualizzazioni</div>'
        f'<div class="pm"><span>{bolla}{risposte}</span><span>{giro}{rilanci}</span><span>{cuore}{cifra(applausi)}</span><span>{barre}{cifra(viste)}</span></div>'
        '</div></div></div>'
    )


def formazione():
    """Miglior undici della giornata di Serie A piu' recente fra i giocatori delle rose, per fantavoto."""
    voti = D.get("votes", {})
    in_rosa = {str(p["id"]) for t in D["teams"] for p in t["pl"]}
    giornate = sorted({int(g) for s in voti.values() for g in s})
    if not giornate:
        return None
    g = str(giornate[-1])
    per_ruolo = {"P": [], "D": [], "C": [], "A": []}
    for i in in_rosa:
        x = voti.get(i, {}).get(g)
        pl = D["P"].get(i)
        if x and x.get("f") is not None and pl and pl["r"] in per_ruolo:
            per_ruolo[pl["r"]].append((x["f"], pl["n"]))
    for r in per_ruolo:
        per_ruolo[r].sort(key=lambda z: (-z[0], z[1]))
    if not per_ruolo["P"]:
        return None
    best = None
    for nome, (d, c, a) in MODULI.items():
        if len(per_ruolo["D"]) < d or len(per_ruolo["C"]) < c or len(per_ruolo["A"]) < a:
            continue
        sel = {"P": per_ruolo["P"][:1], "D": per_ruolo["D"][:d], "C": per_ruolo["C"][:c], "A": per_ruolo["A"][:a]}
        tot = sum(z[0] for r in sel.values() for z in r)
        if best is None or tot > best[0]:
            best = (tot, nome, sel)
    if not best:
        return None
    return int(g), best[1], best[2], best[0]


def svg_formazione(sel):
    """Campo orizzontale: portiere a sinistra, attacco a destra."""
    cols = [("P", 11), ("D", 30), ("C", 53), ("A", 78)]
    out = ['<svg viewBox="0 0 100 58" xmlns="http://www.w3.org/2000/svg"><rect width="100" height="58" fill="#2f6b3a"/>'
           '<g fill="none" stroke="#fff" stroke-width=".5"><rect x="2" y="2" width="96" height="54"/><line x1="50" y1="2" x2="50" y2="56"/><circle cx="50" cy="29" r="8"/>'
           '<rect x="2" y="15" width="13" height="28"/><rect x="85" y="15" width="13" height="28"/></g>']
    for ruolo, x in cols:
        gioc = sel[ruolo]
        for k, (fv, nome) in enumerate(gioc):
            y = 58 * (k + 1) / (len(gioc) + 1)
            cognome = nome.split(" ")[0] if len(nome) > 11 else nome
            out.append(f'<rect x="{x - 4.4}" y="{y - 2.5:.1f}" width="8.8" height="5" rx="2.5" fill="#fff" stroke="var(--red)" stroke-width=".9"/>'
                       f'<text x="{x}" y="{y + 1.15:.1f}" font-family="Inter,sans-serif" font-weight="900" font-size="3.1" text-anchor="middle" fill="#16130e">{html.escape(pt(fv))}</text>'
                       f'<rect x="{x - (len(cognome) * 0.92 + 1.4):.1f}" y="{y + 3.9:.1f}" width="{len(cognome) * 1.84 + 2.8:.1f}" height="3.7" rx="1.8" fill="#000" fill-opacity=".62"/>'
                       f'<text x="{x}" y="{y + 6.4:.1f}" font-family="Inter,sans-serif" font-weight="800" font-size="2.9" text-anchor="middle" fill="#fff">{html.escape(cognome)}</text>')
    out.append("</svg>")
    return "".join(out)


def migliori(n=4):
    voti = D.get("votes", {})
    in_rosa = {str(p["id"]) for t in D["teams"] for p in t["pl"]}
    giornate = sorted({int(g) for s in voti.values() for g in s})
    if not giornate:
        return None, [], []
    g = str(giornate[-1])
    righe = []
    for i in in_rosa:
        x = voti.get(i, {}).get(g)
        pl = D["P"].get(i)
        if x and x.get("f") is not None and pl:
            righe.append((x["f"], pl["n"], pl["t"], pl["r"], x.get("v"), [b for b in x.get("b", []) if b not in ("subentrato", "senza voto", "ammonizione", "espulsione")]))
    righe.sort(key=lambda r: (-r[0], r[1]))
    return int(g), righe[:n], list(reversed(righe[-3:])) if len(righe) > 8 else []


def tab_cl(righe, completa=True):
    h = ["<table><tr><th>#</th><th>Squadra</th><th>G</th>"]
    if completa:
        h.append("<th>V</th><th>N</th><th>P</th><th>GF</th><th>GS</th>")
    h.append("<th>Pt</th>" + ("<th>Fantapunti</th>" if completa else "") + "</tr>")
    for k, r in enumerate(righe, 1):
        h.append(f'<tr class="{"pod" if k <= 3 and completa else ""}"><td class="pos">{k}</td><td>{esc(cap(r["n"]))}</td><td>{r["g"]}</td>')
        if completa:
            h.append(f'<td>{r["v"]}</td><td>{r["x"]}</td><td>{r["p"]}</td><td>{r["gf"]}</td><td>{r["gs"]}</td>')
        h.append(f'<td class="p">{r["pt"]}</td>' + (f'<td>{pt(r["fp"])}</td>' if completa else "") + "</tr>")
    h.append("</table>")
    return "".join(h)


def mercato66(t, n):
    """6.6: righe del riquadro Mercato. testi.json «mercato» (lista di frasi) se c'è, altrimenti gli scambi ufficiali
    arrivati dopo la giornata precedente (girrr/dati/mercato.json, scritto da calcoli/scambi_app.py). Livello editoriale."""
    if t.get("mercato") is not None:
        return [str(x) for x in t["mercato"] if str(x).strip()]
    f = ROOT / "girrr" / "dati" / "mercato.json"
    if not f.exists():
        return []
    import re
    cog = lambda x: re.sub(r"(\s+(?:[A-ZÀ-Ý][a-zà-ý]{0,2}\.)+)+$", "", x).strip() or x   # «Adams C.» → «Adams»
    e = lambda l: l[0] if len(l) == 1 else ", ".join(l[:-1]) + " e " + l[-1]
    righe = []
    for s in json.loads(f.read_text(encoding="utf-8")).get("scambi") or []:
        if s.get("dopo_giornata") != n - 1:
            continue
        da, a = (x.replace("The Blue brothers", "The Blues Brothers") for x in (s["da"], s["a"]))
        arr, par = [cog(x) for x in s["a_cede"]], [cog(x) for x in s["da_cede"]]
        righe.append(f"Affare fatto tra {da} e {a}: {e(arr)} {'approda' if len(arr) == 1 else 'approdano'} in casa {re.sub(r'^The ', '', da)}, "
                     f"mentre {e(par)} {'fa' if len(par) == 1 else 'fanno'} il percorso inverso, destinazione {a}.")
    return righe


def costruisci(t, tema="classico"):
    NEON = '<div class="neon"><b class="s1">Speciale</b><b class="s2">Vice City</b></div>'
    # 6.2: candidati MVP dei tifosi della giornata appena finita (solo se la votazione è aperta)
    from mvp_giornale62 import integra as integra_mvp
    dossier = ROOT / 'girrr/dati/mvp-editoriale.json'
    if dossier.exists():
        ultima = max((x['n'] for x in D['cal']['lega'] if giocata(x)), default=0)
        t = integra_mvp(t, json.loads(dossier.read_text(encoding='utf-8')), ultima, D=D)
    # Cronache 5.5: arricchisce una copia prima della normale impaginazione.
    from giornale_classifica import integra
    attese = json.loads(Path(__file__).with_name("aspettative.json").read_text(encoding="utf-8"))
    t = integra(t, D, attese)
    t = maiuscole(t)
    cal = D["cal"]
    gioc = [x for x in cal["lega"] if giocata(x)]
    ult = gioc[-1] if gioc else None
    pross = next((x for x in cal["lega"] if not giocata(x)), None)
    coppa = next((x for x in cal["cup"] if not giocata(x)), None)
    n = ult["n"] if ult else 0
    ora = ora_uscita(ult)
    data = f"{GIORNI[ora.weekday()]} {ora.day} {MESI[ora.month - 1]} {ora.year}"

    def testata(num):
        return (f'<div class="bar"><span>{esc(data)}</span><span>N° {n}</span><span>Prezzo: 1 fantagol</span></div>'
                if num == 1 else
                f'<div class="bar"><span>O Giornale del Girrr</span><span>{esc(data)}</span><span>N° {n}</span></div>')

    def piede(p):
        return f'<div class="foot"><span>O Giornale del Girrr · O Fant A Girrr</span><span>Pag. {p} di 4</span></div>'

    h = [f"<style>{CSS}{css_tema(tema)}</style>"]
    # ---------- prima pagina
    h.append(f'<section class="pg">{testata(1)}<div class="mast"><img class="lg" style="left:0" src="{logo_uri("logo-lega-o-fant-a-girrr")}"><img class="lg" style="right:0" src="{logo_uri("logo-lega-o-fant-a-girrr")}"><h1>O Giornale del <span>Girrr</span></h1>{NEON if tema == "tropicale" else (SPECIALI[tema][1] if tema in SPECIALI else "")}</div>'
             + (f'<div class="tag">{SPECIALI[tema][2]}</div>' if tema in SPECIALI else '<div class="tag">Il settimanale sportivo della lega O Fant A Girrr · Questa settimana da Vice City</div>' if tema == "tropicale"
                else '<div class="tag">Il settimanale sportivo della lega O Fant A Girrr</div>'))
    h.append(f'<div class="mini occ">{esc(t.get("occhiello") or f"Campionato · {n}ª giornata")}</div>')
    h.append(f'<div class="tit">{esc(t.get("titolone") or t.get("titolo") or "Si comincia")}</div>')
    if t.get("sommario"):
        h.append(f'<div class="som">{esc(t["sommario"])}</div>')
    h.append('<div class="g2"><div>')
    if t.get("apertura"):
        h.append(f'<p class="txt">{esc(t["apertura"])}</p>')
    if ult:
        h.append(f'<div class="tab"><h2>I tabellini · <b>{n}ª giornata</b></h2>')
        com = t.get("commenti") or []
        for k, (casa, pc, pf, fuori, ris) in enumerate(ult["m"]):
            gc, gf = ris.split("-")
            h.append(f'<div class="mt"><div class="a r {"l" if int(gc) < int(gf) else ""}">{esc(cap(casa))}</div><div class="s">{gc} - {gf}</div>'
                     f'<div class="a {"l" if int(gf) < int(gc) else ""}">{esc(cap(fuori))}</div></div>'
                     f'<div class="mp"><i>{pt(pc)}</i><i style="text-align:center">fantapunti</i><i>{pt(pf)}</i></div>')
            if k < len(com) and com[k]:
                h.append(f'<div class="cmm">{esc(com[k])}</div>')
        h.append("</div>")
    fz = formazione()
    if fz:
        gg, modulo, sel, tot = fz
        h.append(f'<div class="tab" style="margin-top:2.6mm"><h2>L\'undici <b>della settimana</b></h2>'
                 f'<div class="fig" style="margin:0;width:100mm">{svg_formazione(sel)}<p>Modulo {modulo} · I migliori fantavoti della {gg}ª di Serie A tra le rose</p></div></div>')
    h.append("</div><div>")
    if t.get("numero"):
        nm = t["numero"]
        h.append(f'<div class="box"><h3>Il numero <b>della settimana</b></h3><div class="big">{esc(nm.get("valore", ""))}</div><div class="bt">{esc(nm.get("testo", ""))}</div></div>')
    if ult:
        h.append('<div class="box"><h3>Il <b>palmarès</b></h3><ul class="pal">')
        for ch, ico, tit, chi, dett in premi(ult["m"]):
            h.append(f'<li><b>{esc(tit)}</b><span>{esc(chi)}</span><br>{esc(dett)}</li>')
        h.append("</ul>")
        h.append("</div>")
    if t.get("premi"):
        h.append(f'<div class="taglio" style="margin-top:3mm;padding:2.4mm 3mm;font-size:9.6pt"><b>Il commento</b>{esc(t["premi"])}</div>')
    h.append("</div></div>")
    h.append(f"{piede(1)}</section>")

    # ---------- pagina 2: classifiche e migliori
    h.append(f'<section class="pg">{testata(2)}<div class="mini occ">Dopo la {n}ª giornata</div><div class="tit" style="font-size:30pt">Le classifiche</div>')
    h.append('<div class="tab"><h2>Campionato · <b>la classifica</b></h2>' + tab_cl(classifica(gioc)) +
             '<p class="nt">Vittoria 3 punti, pareggio 1. A parità di punti conta il totale dei fantapunti. Fonte: classifica Leghe Fantacalcio.</p></div>')
    giocate_cup = [x for x in cal["cup"] if giocata(x)]
    cc = classifica(cal["cup"] if giocate_cup else cal["cup"][:1], coppa=True)
    h.append('<div class="tab"><h2>Champions Cup · <b>i gironi</b></h2>')
    if not giocate_cup:
        h.append('<p class="nt" style="margin:-.6mm 0 1mm">Si parte con la prossima giornata: tutte a zero.</p>')
    h.append('<div class="cols">')
    for g in ("A", "B"):
        h.append(f'<div><div class="gr">Girone {g}</div>{tab_cl([r for r in cc if r["gir"] == g], False)}</div>')
    h.append("</div></div>")
    if t.get("classifiche"):
        h.append(f'<div class="taglio" style="margin-top:3.4mm;padding:2.4mm 4mm"><b>Il commento</b>{esc(t["classifiche"])}</div>')
    g, top, flop = migliori()
    if top:
        h.append(f'<div class="tab"><h2>Serie A, {g}ª giornata · <b>il meglio e il peggio delle rose</b></h2><div class="cols"><div>')
        h.append('<div class="gr" style="margin-top:0">I top</div>')
        for fv, nome, club, r, v, b in top:
            extra = (" · " + ", ".join(b)) if b else ""
            h.append(f'<div class="tp"><b>{esc(nome)}</b> <i>{esc(club)} · {RUOLO.get(r, "")}</i><br>Fantavoto {pt(fv)}{esc(extra)}</div>')
        h.append("</div><div>")
        if flop:
            h.append('<div class="gr" style="margin-top:0">I flop</div>')
            for fv, nome, club, r, v, b in flop:
                h.append(f'<div class="tp"><b>{esc(nome)}</b> <i>{esc(club)} · {RUOLO.get(r, "")}</i><br>Fantavoto {pt(fv)}</div>')
        h.append("</div></div></div>")
    mvp = t.get('mvp_editoriale')
    if mvp and (mvp.get('candidati') or mvp.get('verdetto')):   # 6.2: rubrica MVP dei tifosi, stessi stili della pagina
        h.append('<div class="tab" data-rubrica-mvp><style>[data-rubrica-mvp] .txt:first-letter{color:var(--ink)}</style><h2>MVP <b>dei tifosi</b></h2>')   # capolettera nero: separa dai titoletti rossi (Gianluca)
        v = mvp.get('verdetto')
        if v:   # la vincitrice della giornata precedente, con il capolettera rosso
            h.append('<div class="gr">La vincitrice della ' + str(v['giornata']) + 'ª giornata</div>')
            h.append('<p class="txt">' + esc(v['testo']) + '</p>')
        if mvp.get('candidati'):
            h.append('<div class="gr"' + (' style="clear:both;margin-top:3mm;padding-top:2.2mm;border-top:.3mm solid var(--rule)"' if v else '') + '>Le candidate della ' + str(mvp['giornata']) + 'ª giornata</div>')
            h.append('<div style="clear:both;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4mm">')
            for c in mvp['candidati']:
                h.append('<div style="font-size:9.6pt;line-height:1.42"><b>' + esc(cap(c['squadra'])) + '</b><br>' + esc(c['testo']) + '</div>')
            h.append('</div>')
        h.append('</div>')
    h.append(piede(2) + "</section>")

    # ---------- pagina 3: pagelle, coro della settimana, bufala di mercato
    if ult:
        h.append(f'<section class="pg">{testata(3)}<div class="mini occ">Dopo la {n}ª giornata</div><div class="tit" style="font-size:30pt">Le pagelle</div>')
        pan = panchina(int(ult["sa"]))
        com = t.get("pagelle") or {}
        com = {k.lower(): v for k, v in com.items()} if isinstance(com, dict) else {}
        h.append('<div class="tab" style="margin-top:2.4mm"><h2>Squadra per squadra · <b>il voto della settimana</b></h2><table class="pgl">')
        for k, (sq, fp, att, v, fr) in enumerate(pagelle(ult, gioc)):
            frec = {"su": ' <small style="color:#1f7a3d">▲</small>', "giu": ' <small>▼</small>', "uguale": ' <small style="color:var(--mute)">=</small>'}.get(fr, "")
            testo = com.get(sq.lower()) or commento_pagella(fp - att)
            pn = pan.get(sq)
            if pn and pn[0] > 0:
                a, fa, b, fb = pn[1][0]
                testo_pan = (f'<span class="pan"><b>Panchina</b> · {pt(pn[0])} punti lasciati fuori: '
                             f'{esc(b)} ({pt(fb)}) in panchina, {esc(a)} ({pt(fa)}) titolare.</span>')
            elif pn:
                testo_pan = '<span class="pan"><b>Panchina</b> · formazione perfetta, nessun rimpianto.</span>'
            else:
                testo_pan = ""
            h.append(f'<tr class="{"top" if k < 3 else ""}"><td class="sq">{esc(cap(sq))}<i>{pt(fp)} fantapunti · Attesi {att:.0f}</i></td>'
                     f'<td class="v">{pt(v)}{frec}</td><td class="cm">{esc(testo)}{testo_pan}</td></tr>')
        h.append('</table><p class="nt">Il voto confronta i fantapunti della giornata con quelli che ci si aspettava dalla rosa (voti di quest\'anno e della scorsa stagione). Il 6 è «in linea con la rosa»: ogni 5 fantapunti in più o in meno vale un voto.</p></div>')
        if t.get("coro"):
            h.append('<div class="tab"><h2>Il coro <b>della settimana</b></h2>' + post_social(t["coro"], n) + '</div>')
        merc = mercato66(t, n)   # 6.6: riquadro Mercato, solo se ci sono scambi ufficiali
        if merc:
            h.append('<div class="merc66"><div class="bk">Mercato · Ufficiale</div>' + "".join(f'<p>{esc(x)}</p>' for x in merc) + '</div>')
        if t.get("bufala"):
            b = t["bufala"]
            h.append(f'<div class="bufala"><div class="bk">Bufala di mercato</div><div class="bh">{esc(b.get("titolo", ""))}</div><p>{esc(b.get("testo", ""))}</p></div>')
        h.append(piede(3) + "</section>")

    # ---------- pagina 4: programma e infermeria
    h.append(f'<section class="pg">{testata(4)}<div class="mini occ">Cosa ci aspetta</div><div class="tit" style="font-size:30pt">Il prossimo turno</div><div class="cols" style="margin-top:2mm">')
    h.append('<div class="tab"><h2>Campionato</h2>')
    if pross:
        h.append(f'<div class="gr" style="margin-top:0">{pross["n"]}ª giornata · Serie A G{pross["sa"]}</div>')
        for casa, _, _, fuori, _ in pross["m"]:
            h.append(f'<div class="gm"><span>{esc(cap(casa))}</span><em>VS</em><span>{esc(cap(fuori))}</span></div>')
    if t.get("prossima"):
        h.append(f'<p class="nt">{esc(t["prossima"])}</p>')
    h.append('</div><div class="tab"><h2>Champions Cup</h2>')
    if coppa:
        h.append(f'<div class="gr" style="margin-top:0">{coppa["n"]}ª giornata · Serie A G{coppa["sa"]}</div>')
        for gname in ("A", "B"):
            h.append(f'<div class="gr" style="color:var(--ink)">Girone {gname}</div>')
            for gir, casa, _, _, fuori, _ in coppa["m"]:
                if gir == gname:
                    h.append(f'<div class="gm"><span>{esc(cap(casa))}</span><em>VS</em><span>{esc(cap(fuori))}</span></div>')
            for gir, sq in coppa.get("rest", []):
                if gir == gname:
                    h.append(f'<p class="nt" style="margin:.6mm 0 0">Riposa: {esc(cap(sq))}</p>')
    if t.get("coppa"):
        h.append(f'<p class="nt">{esc(t["coppa"])}</p>')
    h.append("</div></div>")
    pan = panchina(int(ult["sa"])) if ult else {}
    rim = sorted([(v[0], sq, v[1]) for sq, v in pan.items() if v[0] > 0], reverse=True)[:3]
    if rim:
        h.append('<div class="rimp"><div class="rk">Rimpianti</div><div class="rh">La panchina della settimana</div>')
        for k2, (tot, sq, sw) in enumerate(rim):
            a, fa, b, fb = sw[0]
            h.append(f'<div class="rr"><b>{k2 + 1}. {esc(cap(sq))}</b><span>{esc(b)} in panchina ({pt(fb)}), {esc(a)} titolare ({pt(fa)})</span><em>-{pt(tot)}</em></div>')
        zero = [cap(sq) for sq, v in pan.items() if v[0] == 0]
        if zero:
            h.append(f'<p class="nt" style="margin:1.2mm 0 0">Zero rimpianti: {esc(", ".join(zero))}.</p>')
        h.append('</div>')
    in_rosa = {p["id"] for tt in D["teams"] for p in tt["pl"]}
    inf = [e for e in D.get("inj", []) if e.get("id") in in_rosa]
    inf.sort(key=lambda e: {"sì": 0, "in dubbio": 1}.get(e.get("k"), 2))
    h.append('<div class="tab"><h2>Il bollettino <b>medico</b></h2>')
    if inf:
        h.append("<table><tr><th style='text-align:left'>Giocatore</th><th style='text-align:left'>Squadra</th><th style='text-align:left'>Problema</th><th style='text-align:left'>Rientro</th><th>Turno</th></tr>")
        for e in inf[:13]:
            salta = e.get("k") == "sì"
            h.append(f'<tr><td style="text-align:left"><b>{esc(e["n"])}</b></td><td style="text-align:left">{esc(e["t"])}</td><td style="text-align:left">{esc(e["w"])}</td>'
                     f'<td style="text-align:left">{esc(e["b"])}</td><td><span class="st {"s" if salta else ""}">{"Salta" if salta else "Dubbio"}</span></td></tr>')
        h.append("</table>")
    if t.get("infortunati"):
        h.append(f'<p class="nt">{esc(t["infortunati"])}</p>')
    h.append(f'<div class="spm"><span>Il bollettino medico è offerto da</span><img src="{logo_uri(SPONSOR_MEDICO)}"></div>')
    h.append("</div>")
    if t.get("chiusura"):
        h.append(f'<div class="taglio"><b>Taglio basso</b>{esc(t["chiusura"])}</div>')
    h.append('<div class="spb"><span>Questo numero è gentilmente offerto da</span>' + "".join(f'<img src="{logo_uri(x)}">' for x in scegli_sponsor(n)) + '</div>')
    h.append(piede(4) + "</section>")
    return "<!doctype html><html lang='it'><head><meta charset='utf-8'><title>O Giornale del Girrr</title></head><body>" + "".join(h) + "</body></html>", n


# Controllo e correzione dell'impaginazione. Ogni pagina e' alta 297 mm con overflow nascosto: il contenuto che supera il
# piede verrebbe tagliato. Qui si misura e, se serve, si compatta a gradini (titolo, campo, testi, spazi) e in ultima
# istanza si riduce in scala, fino a un minimo leggibile. Se non basta, il PDF non esce (vedi main).
FIT_JS = """() => {
  const MM = 96 / 25.4, GAP = 2.5 * MM, MINSCALA = 0.84;
  const fs = (e) => parseFloat(getComputedStyle(e).fontSize);
  const mul = (sel, f, root) => root.querySelectorAll(sel).forEach(e => { e.style.fontSize = (fs(e) * f) + 'px'; });
  const SCALINI = [
    pc => { mul('.tit', 0.9, pc); pc.querySelectorAll('.fig').forEach(e => { if (e.style.width) e.style.width = '88mm'; }); },
    pc => { mul('.tit', 0.9, pc); mul('.txt', 0.95, pc); mul('.cmm', 0.95, pc); mul('.taglio', 0.95, pc); pc.querySelectorAll('.fig').forEach(e => { if (e.style.width) e.style.width = '76mm'; }); },
    pc => { mul('.big', 0.85, pc); mul('.som', 0.94, pc); mul('.fin', 0.95, pc);
            pc.querySelectorAll('.tab').forEach(e => { e.style.marginTop = '2.6mm'; });
            pc.querySelectorAll('.box').forEach(e => { e.style.marginBottom = '2.2mm'; });
            pc.querySelectorAll('.taglio').forEach(e => { e.style.marginTop = '2.4mm'; e.style.padding = '2mm 3mm'; }); },
  ];
  return [...document.querySelectorAll('.pg')].map((pg, i) => {
    const foot = pg.querySelector('.foot');
    const pc = document.createElement('div');
    pc.className = 'pc';
    [...pg.children].forEach(c => { if (c !== foot) pc.appendChild(c); });
    pg.insertBefore(pc, foot);
    const limite = () => foot.getBoundingClientRect().top - GAP;
    const fondo = () => { let m = 0; pc.querySelectorAll('*').forEach(e => { const r = e.getBoundingClientRect(); if (r.height > 0 && r.bottom > m) m = r.bottom; }); return m; };
    let livello = 0, scala = 1;
    while (fondo() > limite() && livello < SCALINI.length) { SCALINI[livello](pc); livello++; }
    pc.style.transformOrigin = 'top left';
    while (fondo() > limite() && scala > MINSCALA) {
      scala = Math.round((scala - 0.01) * 100) / 100;
      pc.style.transform = 'scale(' + scala + ')';
      pc.style.width = (100 / scala) + '%';
    }
    const margine = (limite() - fondo()) / MM;
    return { pag: i + 1, livello, scala, margine: margine.toFixed(1), ci_sta: fondo() <= limite() };
  });
}"""


def main():
    tema = "classico"
    if "--tema" in sys.argv:  # solo «tropicale» cambia l'aspetto; ogni altro valore resta il classico
        k = sys.argv.index("--tema")
        if k + 1 < len(sys.argv) and sys.argv[k + 1] in ("tropicale", "inverno", "natale", "capodanno"):
            tema = sys.argv[k + 1]
        del sys.argv[k:k + 2]
    t = {}
    if len(sys.argv) > 1 and Path(sys.argv[1]).exists():
        t = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    pagina, n = costruisci(t, tema)
    # Skin Inverno (Gianluca, 30 novembre 2026): senza --tema, i numeri delle feste prendono da soli la carta dell'edizione.
    # 10 e 11 Winter, 12 Christmas (ultimo prima della pausa di Natale), 13 New Year; dal 14 di nuovo il classico.
    if tema == "classico" and n in EDIZIONI_INVERNO:
        tema = EDIZIONI_INVERNO[n]
        pagina, n = costruisci(t, tema)
    if tema == "tropicale" and n != 8:  # edizione specialissima: solo il n. 8 (Gianluca, 24 novembre 2026)
        print("Il tema «tropicale» vale solo per il n. 8: uso il classico.")
        tema = "classico"
        pagina, n = costruisci(t, tema)
    uscita = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "riepiloghi" / f"settimana-{n:02d}.pdf"
    uscita.parent.mkdir(parents=True, exist_ok=True)
    tmp = uscita.with_suffix(".html")
    tmp.write_text(pagina, encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto(tmp.resolve().as_uri())
        # Controllo impaginazione: se una pagina sborda oltre il piede, la si compatta finche' ci sta
        esito = pg.evaluate(FIT_JS)
        pg.pdf(path=str(uscita), width="210mm", height="297mm", print_background=True, prefer_css_page_size=True)
        b.close()
    tmp.unlink()
    male = []
    for r in esito:
        liv = f"compattata (livello {r['livello']}" + (f", scala {r['scala']}" if r["scala"] < 1 else "") + ")" if r["livello"] or r["scala"] < 1 else "ok"
        print(f"Pagina {r['pag']}: {liv}, margine finale {r['margine']} mm")
        if not r["ci_sta"]:
            male.append(r["pag"])
    if male:
        sys.exit(f"ERRORE impaginazione: le pagine {male} sbordano anche dopo la compattazione. Accorcia i testi in testi.json.")
    # scheda dell'uscita per l'archivio del sito (numero, data, titolo)
    _g = [x for x in D["cal"]["lega"] if giocata(x)]
    ora = ora_uscita(_g[-1] if _g else None)
    scheda = {"n": n, "pub": ora.astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:%M:%SZ"), "data": f"{GIORNI[ora.weekday()]} {ora.day} {MESI[ora.month - 1]} {ora.year}", "iso": ora.date().isoformat(),
              "occhiello": t.get("occhiello", ""), "titolone": t.get("titolone") or t.get("titolo", ""), "sommario": t.get("sommario", "")}
    uscita.with_suffix(".json").write_text(json.dumps(scheda, ensure_ascii=False, indent=1), encoding="utf-8")
    print(uscita)


if __name__ == "__main__":
    main()
