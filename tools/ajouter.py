#!/usr/bin/env python3
"""Ajoute aux jeux le contenu de tools/contenu/ajout/*.txt, en écartant tout ce qui existe déjà (ou presque).
   Relançable sans risque : une ligne déjà présente est ignorée. Ensuite : python3 tools/inject.py"""
import json, os, re, sys, unicodedata
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; A = R + "tools/contenu/ajout/"
STOP = set("le la les un une des de du d l a au aux en et est sont dans sur pour par qui que qu quel quelle quels quelles quoi combien comment ou y il elle on ce c s se son sa ses the t je tu n ne pas plus avec environ compte t-il -t-on".split())
fold = lambda s: "".join(c for c in unicodedata.normalize("NFD", s.lower().replace("œ", "oe")) if not unicodedata.combining(c))
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", fold(s)).strip()
key = lambda s: re.sub(r"^(le|la|les|l|un|une|des|du|de la|d) ", "", norm(s))
toks = lambda s: frozenset(w for w in norm(s).split() if w not in STOP)
lines = lambda f: [l.strip() for l in open(A + f + ".txt", encoding="utf-8") if l.strip()]
SKIP, ADD = [], {}
class Page:
    def __init__(s, d): s.p = R + d + "/index.html"; s.d = d; s.t = open(s.p, encoding="utf-8").read()
    def get(s, start):
        i = re.search(start, s.t).end(); v, e = json.JSONDecoder().raw_decode(s.t[i:]); return i, i + e, v
    def put(s, i, e, v, multi=False):
        s.t = s.t[:i] + ("[\n    " + ",\n    ".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in v) + "\n  ]" if multi else json.dumps(v, ensure_ascii=False)) + s.t[e:]
    def save(s): open(s.p, "w", encoding="utf-8").write(s.t)
def merge(where, old, new, text=lambda x: x, near=.72, ans=None):
    """old est complété sur place ; on compare le texte exact puis les mots importants"""
    ks = {key(text(x)) for x in old}; T = [(toks(text(x)), ans(x) if ans else None) for x in old] if near else []; n = 0
    for x in new:
        k = key(text(x)); t = toks(text(x))
        if k in ks: SKIP.append((where, "=", text(x))); continue
        if near and len(t) > 1:
            m = next((o for o in T if o[0] and (len(t & o[0]) / len(t | o[0]) >= near or (ans and key(ans(x)) == key(o[1] or "") and len(t & o[0]) / len(t | o[0]) >= .4))), None)
            if m: SKIP.append((where, "~", text(x))); continue
        ks.add(k); T.append((t, ans(x) if ans else None)); old.append(x); n += 1
    ADD[where] = ADD.get(where, 0) + n
def arr(d, name, new, **k):
    p = Page(d); i, e, v = p.get(rf"(?:const|let) {name} = "); merge(d + "." + name, v, new, **k); p.put(i, e, v); p.save()
cut = lambda l, c="|": [x.strip() for x in l.split(c)]
def qcm(f):
    for l in lines(f):
        x = cut(l); yield x
# quiz
D = [[int(x[0]), x[1], x[2], *x[3:]] for x in qcm("drop")]; assert all(len(x) == 7 and len(set(x[3:])) == 4 for x in D), [x for x in D if len(x) != 7]
arr("drop", "Q", D, text=lambda x: x[2], ans=lambda x: x[3])
D = [[int(x[0]), *x[1:]] for x in qcm("millions")]; assert all(len(x) == 6 and len(set(x[2:])) == 4 for x in D), [x for x in D if len(x) != 6]
arr("millions", "Q", D, text=lambda x: x[1], ans=lambda x: x[2])
D = [[*x[1:], int(x[0])] for x in qcm("nug")]; assert all(len(x) == 6 for x in D)
arr("burger", "NUG", D, text=lambda x: x[0], ans=lambda x: x[1])
arr("burger", "ADD", [[x[1], x[2], int(x[0])] for x in qcm("add")], text=lambda x: x[0], ans=lambda x: x[1])
arr("maillon", "Q", [x for x in qcm("maillon")], text=lambda x: x[0], ans=lambda x: x[1])
M, cur = [], None
for l in lines("menus"):
    if l[0] == "#": t, lv = cut(l[1:]); cur = [t, [], int(lv)]; M.append(cur)
    else: cur[1].append(cut(l))
assert all(len(m[1]) == 6 and all(len(q) == 2 for q in m[1]) for m in M), [(m[0], len(m[1])) for m in M]
arr("burger", "MENUS", M, text=lambda x: x[0] + " " + str(x[2]), near=0)
L = []
for x in qcm("sel"):
    it = [y.rsplit(":", 1) for y in cut(x[3], ";")]; assert len(it) == 10 and {b for _, b in it} == {"A", "B"}, (x[1], len(it)); L.append([x[1], x[2], it, int(x[0])])
arr("burger", "SEL", L, text=lambda x: x[0] + " " + x[1], near=0)
arr("chiffre", "QS", [(x + [""])[:3] for x in qcm("chiffre")], text=lambda x: x[0], ans=lambda x: x[1])
E_ = [[int(m[1]), m[2], c] for l in lines("timeline") for c, r in [l.split("|", 1)] for y in cut(r, ";") for m in [re.fullmatch(r"(-?\d+) (.+)", y)]]
arr("timeline", "E", E_, text=lambda x: x[1], near=.6)
arr("roue", "P", [[c, y] for l in lines("roue") for c, r in [l.split("|", 1)] for y in cut(r, ";")], text=lambda x: x[1], near=.8)
# potes
p = Page("classement"); i, e, v = p.get(r"const QF = "); flat = [q for _, l in v for q in l]; new = {c: cut(r, ";") for l in lines("classement") for c, r in [l.split("|", 1)]}
for c, l in v:
    b = len(flat); merge("classement.QF", flat, new[c], near=.75); l += flat[b:]
p.put(i, e, v); p.save()
arr("regle", "RULES", [x for x in qcm("regle")], text=lambda x: x[1], near=.7)
p = Page("topten"); i, e, v = p.get(r"const TF = "); flat = [q for _, l in v for q in l]
for c, l in v:
    b = len(flat); merge("topten.TF", flat, [cut(r, " : ") for x in lines("topten") for c2, r in [x.split("|", 1)] if c2 == c], text=lambda x: x[0], near=.75); l += flat[b:]
assert all(len(q) == 3 for q in flat); p.put(i, e, v); p.save()
arr("zamours", "QM", [[int(x[0]), x[1], x[2], "@" if x[3] == "@" else cut(x[3], ";")] for x in qcm("zamours")], text=lambda x: x[1], near=.8)
arr("zamours", "QF", [[int(c), f"Qui de vous deux {y} ?"] for l in lines("zamours_f") for c, r in [l.split("|", 1)] for y in cut(r, ";")], text=lambda x: x[1], near=.72)
S = [[a, cut(b, ";")] for l in lines("spy") for a, b in [cut(l)]]; assert all(len(x[1]) == 6 for x in S), [x for x in S if len(x[1]) != 6]
arr("spy", "PLACES", S, text=lambda x: x[0], near=.99)
S = [[a, cut(b, ";")] for l in lines("devineuf") for a, b in [cut(l)]]; assert all(len(x[1]) == 9 == len(set(x[1])) for x in S), [x[0] for x in S if len(set(x[1])) != 9]
arr("devineuf", "Q", S, text=lambda x: x[0], near=.99)
S = [[a, cut(b, ";")] for l in lines("tabou") for a, b in [cut(l)]]; assert all(len(x[1]) == 5 for x in S), [x for x in S if len(x[1]) != 5]
arr("tabou", "CARDS", S, text=lambda x: x[0], near=0)
F, cur = [], None
for l in lines("famille"):
    if l[:2] == "##": cur = l[3:]; continue
    q, a = cut(l); an = [[m[1], int(m[2])] for y in cut(a, ";") for m in [re.fullmatch(r"(.+?)\s+(\d+)", y)]]; pts = [y[1] for y in an]
    assert len(an) == 6 and pts == sorted(pts, reverse=True) and 60 <= sum(pts) <= 100, (q, sum(pts), pts); F.append([q, an, cur])
arr("famille", "Q", F, text=lambda x: x[0].replace("Citez", ""), near=.99)
for d in ("hitster", "blind", "tune"): arr(d, "SONGS", [[int(x[0]), *x[1:]] for x in qcm("songs")], text=lambda x: x[1] + " " + x[2], near=0)
arr("piege", "QUESTIONS", [x for x in qcm("piege")], text=lambda x: x[0], near=.8); arr("piege", "OSEES", [x for x in qcm("piege_o")], text=lambda x: x[0], near=.8)
p = Page("preferes")
for c in dict.fromkeys(x[0] for x in qcm("preferes")):
    i, e, v = p.get(rf'\n  {c}: \{{ n: "[^"]+", q: '); merge("preferes", v, [x[1:] for x in qcm("preferes") if x[0] == c], text=lambda x: " ".join(x), near=.7); p.put(i, e, v, True)
p.save()
p = Page("apero")
for c in dict.fromkeys(x[0] for x in qcm("apero")):
    m = re.search(rf"\n  {c}: (?=\[)", p.t); b = m.end(); d = 0; q = False; j = b     # tableau JS : on cherche sa fin, puis on ajoute à la suite
    while True:
        ch = p.t[j]
        if q: j += ch == "\\"; q = ch != '"' if ch != "\\" else True
        elif ch == '"': q = True
        elif ch == "[": d += 1
        elif ch == "]":
            d -= 1
            if not d: break
        j += 1
    v = re.findall(r'"((?:[^"\\]|\\.)*)"', p.t[b:j]); n0 = len(v); merge("apero", v, [l.split("|", 1)[1] for l in lines("apero") if l.startswith(c + "|")], near=.8)
    if len(v) > n0: h = p.t[b:j].rstrip().rstrip(","); p.t = p.t[:b] + h + "".join(",\n    " + json.dumps(x, ensure_ascii=False) for x in v[n0:]) + "\n  " + p.t[j:]
p.save()
# mots
W, cur = {}, None
for l in lines("mots"):
    if l[0] == "#": cur = l[3:]; continue
    W[cur] = cut(l, ",")
one = [w for w in W["concret"] if " " not in w and "-" not in w]
arr("codes", "WORDS", one, near=0); arr("justone", "W", W["concret"] + W["abstrait"], near=0); arr("mdp", "MOTS", one + W["abstrait"], near=0)
p = Page("motcache"); i, e, v = p.get(r"const LEVELS = "); allw = v["Facile"] + v["Moyen"] + v["Difficile"]
for lv, l in (("Moyen", W["concret"]), ("Difficile", W["abstrait"])): b = len(allw); merge("motcache", allw, l, near=0); v[lv] += allw[b:]
p.put(i, e, v); p.save()
C = {c: cut(r, ",") for l in lines("artiste") for c, r in [l.split("|", 1)]}
p = Page("artiste"); i, e, v = p.get(r"const CATS = "); [merge("artiste", v[c], l, near=0) for c, l in C.items()]; p.put(i, e, v); p.save()
stars = [w for l in lines("time") for w in cut(l, ",")]
arr("time", "DECK", stars, near=0); arr("tete", "DECK", stars, near=0)
p = Page("tete")
for c, l in (("animaux", C["Animaux"]), ("metiers", C["Métiers"]), ("sports", C["Sports"]), ("mimes", C["Actions"]), ("bouffe", C["Nourriture"]), ("objets", C["Objets"] + W["concret"][::4]), ("persos", C["Personnages"])):
    i, e, v = p.get(rf'id: "{c}"[^\n]*?words: '); merge("tete.cats", v, l, near=0); p.put(i, e, v)
p.save()
pairs = lambda f: [cut(y) for l in lines(f) for y in cut(l, ";")]
P = pairs("milieu"); assert all(len(x) == 2 for x in P); arr("milieu", "SPECTRES", P, text=lambda x: " ".join(x), near=0)
P = pairs("cover"); assert all(len(x) == 2 for x in P)
p = Page("cover"); i, e, v = p.get(r"const CLASSIC = "); ks = {frozenset(map(key, x)) for x in v}; n0 = len(v)
for x in P:
    k = frozenset(map(key, x))
    if len(k) == 2 and k not in ks: ks.add(k); v.append(x)
ADD["cover"] = len(v) - n0; p.put(i, e, v); p.save()
arr("crack", "LISTS", lines("crack"), near=0); arr("boum", "TH", lines("boum_th"), near=0); arr("gartic", "ID", lines("gartic"), near=.75)
p = Page("dessin"); i, e, v = p.get(r"const W = "); allw = [w for l in v for w in l]
for l in lines("dessin"):
    c, r = l.split("|", 1); b = len(allw); merge("dessin", allw, cut(r, ","), near=0); v[int(c)] += allw[b:]
p.put(i, e, v); p.save()
for k, n in ADD.items(): print(f"{k:20} +{n}")
print("total", sum(ADD.values()), "| écartés", len(SKIP))
if "-v" in sys.argv: print("\n".join(f"{a} {b} {c}" for a, b, c in SKIP))
