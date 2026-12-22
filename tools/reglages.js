// ---- sons communs : les jeux « vibrent » déjà à chaque moment fort, on y associe un son (utile aussi sur iPhone, qui ne vibre pas)
(() => {
  const f = location.pathname.split("/").filter(Boolean).pop() || "";
  const quiet = typeof SFX !== "undefined" || ["hitster", "blind", "tune"].includes(f);   // ces jeux ont déjà leurs sons ou de la musique
  let ac = null;
  const tone = (fr, t0, d, type, v, to) => {
    try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === "suspended") ac.resume(); } catch (e) { return; }
    const o = ac.createOscillator(), g = ac.createGain(), t = ac.currentTime + t0;
    o.type = type; o.frequency.setValueAtTime(fr, t); if (to) o.frequency.exponentialRampToValueAtTime(to, t + d);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .008); g.gain.exponentialRampToValueAtTime(.0008, t + d); o.connect(g).connect(ac.destination); o.start(t); o.stop(t + d + .04);
  };
  const FX = {
    tap: () => tone(620, 0, .05, "triangle", .07), pop: () => tone(420, 0, .09, "triangle", .12, 760),
    good: () => [784, 988, 1319].forEach((x, i) => tone(x, i * .07, .32, "triangle", .15)),
    bad: () => { tone(196, 0, .3, "sawtooth", .09); tone(147, .16, .42, "sawtooth", .09); },
    drum: () => { tone(150, 0, .4, "sine", .3, 50); tone(98, .16, .7, "triangle", .2); },
    gong: () => { tone(523, 0, .5, "triangle", .16); tone(392, .16, .5, "triangle", .16); tone(262, .32, .8, "triangle", .18); },
    win: () => [523, 659, 784, 1047, 784, 1047, 1319].forEach((x, i) => tone(x, i * .12, .5, "triangle", .16)),
  };
  const pick = p => {
    if (!Array.isArray(p)) return p >= 100 ? "gong" : p >= 15 ? "pop" : "tap";
    const a = p[0], z = p[p.length - 1];
    return a >= 150 ? "gong" : a >= 60 ? "bad" : p.length > 1 && z >= 60 ? "drum" : a <= 20 ? "pop" : "good";
  };
  const native = navigator.vibrate ? navigator.vibrate.bind(navigator) : null;
  const vib = p => { if (!quiet && REG.son && p) FX[pick(p)](); return REG.vib && native ? native(p) : true; };
  try { Object.defineProperty(navigator, "vibrate", { value: vib, configurable: true }); } catch (e) {}
  if (!quiet && typeof confetti === "function") { const c = window.confetti; window.confetti = function () { if (REG.son) setTimeout(FX.win, 120); return c.apply(this, arguments); }; }

  // ---- panneau de réglages, le même dans le menu et dans chaque jeu
  const GEAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h9M17 7h3M4 17h3M11 17h9" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round"/><circle cx="15" cy="7" r="2.4" fill="none" stroke="currentColor" stroke-width="2.3"/><circle cx="9" cy="17" r="2.4" fill="none" stroke="currentColor" stroke-width="2.3"/></svg>';
  const store = () => { try { localStorage.setItem("tablee_reglages", JSON.stringify(REG)); } catch (e) {} };
  const mine = k => /^(tablee|aura)/.test(k);
  let box = null, msg = "", sure = false;
  const sw = (k, t, d) => `<button class="rl" role="switch" aria-checked="${!!REG[k]}" data-rg="${k}"><span class="rn">${t}<small>${d}</small></span><i class="rs"></i></button>`;
  const seg = (k, t, o) => `<div class="rl col"><span class="rn">${t}</span><div class="rg">${o.map(([v, l]) => `<button class="${REG[k] === v ? "on" : ""}" data-rs="${k}:${v}">${l}</button>`).join("")}</div></div>`;
  function paint() {
    box.innerHTML = `<div role="dialog" aria-modal="true" aria-label="Réglages"><h2>Réglages</h2>
      <div class="rb">${sw("son", "Sons des jeux", "Buzzers, dings et fanfares. La musique des blind tests reste.")}${sw("vib", "Vibrations", native ? "Une petite secousse à chaque action" : "Pas disponibles sur ce téléphone")}</div>
      <div class="rb">${seg("theme", "Apparence", [["auto", "Auto"], ["light", "Clair"], ["dark", "Sombre"]])}${seg("taille", "Taille du texte", [["m", "Normale"], ["l", "Grande"], ["xl", "Très grande"]])}
        ${sw("calme", "Réduire les animations", "Pour un vieux téléphone ou plus de confort")}${sw("saison", "Décor de saison", "La neige en décembre dans le menu")}</div>
      <div class="rd"><button class="rk" data-rx="save">Sauvegarder mes données</button><button class="rk" data-rx="load">Restaurer</button><button class="rk del" data-rx="wipe">${sure ? "Sûr ? Retouche pour tout effacer" : "Effacer tous les scores et joueurs"}</button></div>
      ${msg ? `<div class="rm" role="status">${msg}</div>` : ""}
      <button class="rk main" data-rx="close">OK</button></div>`;
  }
  window.openReglages = () => { if (box) return; msg = ""; sure = false; box = document.createElement("div"); box.className = "rgs"; document.body.appendChild(box); paint();
    box.addEventListener("click", async e => {
      e.stopPropagation();
      const b = e.target.closest("button"); if (e.target === box) return close(); if (!b) return;
      const top = box.firstChild.scrollTop; msg = "";
      if (b.dataset.rg) { REG[b.dataset.rg] = REG[b.dataset.rg] ? 0 : 1; if (b.dataset.rg === "son" && REG.son) FX.good(); sure = false; }
      else if (b.dataset.rs) { const [k, v] = b.dataset.rs.split(":"); REG[k] = v; sure = false; }
      else switch (b.dataset.rx) {
        case "close": return close();
        case "save": await backup(); break;
        case "load": inp.click(); return;
        case "wipe": if (!sure) { sure = true; break; } Object.keys(localStorage).filter(k => mine(k) && k !== "tablee_reglages").forEach(k => localStorage.removeItem(k)); location.reload(); return;
      }
      store(); applyReg(); dispatchEvent(new Event("tablee:reglages")); if (box) { paint(); box.firstChild.style.animation = "none"; box.firstChild.scrollTop = top; }
    }); };
  const close = () => { if (box) box.remove(); box = null; };
  async function backup() {
    const d = {}; Object.keys(localStorage).filter(mine).forEach(k => d[k] = localStorage.getItem(k));
    const file = new File([JSON.stringify({ app: "tablee", v: 1, date: new Date().toISOString(), data: d })], `tablee-sauvegarde-${new Date().toISOString().slice(0, 10)}.json`, { type: "application/json" });
    try { if (navigator.canShare && navigator.canShare({ files: [file] })) { await navigator.share({ files: [file], title: "Sauvegarde Tablée" }); msg = "Sauvegarde prête. Garde bien ce fichier."; return; } } catch (e) { if (e.name === "AbortError") return; }
    const a = document.createElement("a"); a.href = URL.createObjectURL(file); a.download = file.name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); msg = "Fichier de sauvegarde téléchargé.";
  }
  const inp = document.createElement("input"); inp.type = "file"; inp.accept = ".json,application/json"; inp.hidden = true; document.body.appendChild(inp);
  inp.onchange = async () => { const f = inp.files[0]; inp.value = ""; if (!f) return;
    try { const j = JSON.parse(await f.text()), ks = Object.keys(j.data || {}).filter(k => mine(k) && typeof j.data[k] === "string"); if (j.app !== "tablee" || !ks.length) throw 0;
      ks.forEach(k => { JSON.parse(j.data[k]); }); ks.forEach(k => localStorage.setItem(k, j.data[k])); location.reload();
    } catch (e) { msg = "Ce fichier n'est pas une sauvegarde Tablée."; if (box) paint(); } };
  // bouton en haut à droite de l'accueil de chaque jeu
  const app = document.getElementById("app");
  if (app) { const b = document.createElement("button"); b.id = "regb"; b.type = "button"; b.setAttribute("aria-label", "Réglages"); b.innerHTML = GEAR; b.onclick = e => { e.stopPropagation(); openReglages(); }; document.body.appendChild(b);
    const sync = () => { b.hidden = !app.querySelector(".backmenu") || !!document.getElementById("sopill"); }; sync(); new MutationObserver(sync).observe(app, { childList: true }); }
})();
