#!/usr/bin/env python3
"""Applique la couche commune (tools/) à toutes les pages. À relancer après chaque changement dans tools/ ou dans un jeu.
   python3 tools/inject.py"""
import glob, html, json, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = f"{R}/tools/"
rd = lambda f: open(T + f, encoding="utf-8").read().strip("\n") + "\n"
HEAD, CSS, JS, RCSS, RJS = rd("head.js"), rd("shared.css"), rd("shared.js"), rd("reglages.css"), rd("reglages.js")
KEYS = json.load(open(T + "keys.json"))            # clés de stockage de tous les jeux : les prénoms sont partagés
GAMES = json.load(open(T + "games.json"))          # nom et description de chaque jeu, pour l'aperçu des liens
GC = json.load(open(T + "config.json")).get("goatcounter", "")
BASE = "https://artercamille.github.io/undercovertelephone/"
def og(folder):
    e = lambda t: html.escape(t, quote=True); g = GAMES.get(folder)
    if g: t, d, img, url = f"{g['name']} · Tablée", f"{g['desc']} Jouable avec un seul téléphone pour toute la table, gratuit.", folder, f"{BASE}{folder}/"
    elif folder == "palmares": t, d, img, url = "Palmarès · Tablée", "Niveaux, trophées et statistiques de chaque joueur, tous jeux confondus.", "tablee", f"{BASE}palmares/"
    else: t, d, img, url = f"Tablée · {len(GAMES)} jeux de soirée sur un seul téléphone", "Une famille en or, Undercover, Loup-garou, Time's Up, Blind test… Un téléphone pour toute la table, gratuit, sans compte.", "tablee", BASE
    gc = f'<!-- gc --><script data-goatcounter="https://{GC}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script><!-- /gc -->\n' if GC else ""
    return (f'<!-- og -->\n<meta property="og:type" content="website">\n<meta property="og:site_name" content="Tablée">\n<meta property="og:locale" content="fr_FR">\n<meta property="og:title" content="{e(t)}">\n<meta property="og:description" content="{e(d)}">\n'
      f'<meta property="og:image" content="{BASE}og/{img}.jpg">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n<meta property="og:url" content="{url}">\n<meta name="twitter:card" content="summary_large_image">\n<!-- /og -->\n{gc}')
def cut(s):
    s = re.sub(r"<!-- og -->.*?<!-- /og -->\n", "", s, flags=re.S); s = re.sub(r"<!-- gc -->.*?<!-- /gc -->\n", "", s, flags=re.S)
    for tag, i in (("style", "polish"), ("script", "avph"), ("script", "polish-js"), ("style", "regcss"), ("script", "regjs")):
        s = re.sub(rf'<{tag} id="{i}">.*?</{tag}>\n?', "", s, flags=re.S)
    return s
n = 0
for f in sorted(glob.glob(f"{R}/*/index.html")) + [f"{R}/index.html"]:
    folder = os.path.basename(os.path.dirname(f)); menu = os.path.dirname(f) == R
    s = cut(open(f, encoding="utf-8").read())
    s = re.sub(r'\["auracover_poche5", "auraspy1"(?:, "[a-z_0-9]+")*\]', lambda m: json.dumps(KEYS), s)
    # catalogue des jeux embarqué dans le mode soirée et le palmarès
    if "const GAMES = " in s:
        i = s.index("const GAMES = ") + 14; e = json.JSONDecoder().raw_decode(s[i:])[1]
        s = s[:i] + json.dumps({k: {x: v[x] for x in ("name", "desc", "g1", "g2", "svg", "mn", "mx", "key", "mode")} for k, v in GAMES.items()}, ensure_ascii=False) + s[i + e:]
    if menu: s = re.sub(r"<b>\d+ jeux de soirée</b>", f"<b>{len(GAMES)} jeux de soirée</b>", s)
    s = s.replace("<title>", og("" if menu else folder) + f'<script id="avph">{HEAD}</script>\n<title>', 1)
    s = s.replace("</head>", (f'<style id="polish">\n{CSS}</style>\n' if not menu else "") + f'<style id="regcss">\n{RCSS}</style>\n</head>', 1)
    i = s.rindex("</body>")
    s = s[:i] + (f'<script id="polish-js">\n{JS}</script>\n' if not menu else "") + f'<script id="regjs">\n{RJS}</script>\n' + s[i:]
    open(f, "w", encoding="utf-8").write(s); n += 1
print(n, "pages")
