(() => {
  const app = document.getElementById("app"); if (!app) return;
  const key = () => { try { const g = S.game; return S.screen + "|" + (g ? (g.turn ?? g.round ?? "") + "/" + (g.deal ?? g.gi ?? "") : ""); } catch (e) { return null; } };
  const deco = () => { const b = app.querySelector(".brand"); if (!b || b.querySelector(".wm")) return; const s = b.querySelector(".mark svg"); if (!s) return;
    for (const c of ["wm", "wm wl"]) { const x = s.cloneNode(true); x.setAttribute("class", c); x.setAttribute("aria-hidden", "true"); b.prepend(x); } };
  let last = key(); deco();
  new MutationObserver(() => { deco(); const k = key(); if (k === null || k === last) return; last = k;
    app.classList.remove("enter"); void app.offsetWidth; app.classList.add("enter"); }).observe(app, { childList: true });
  app.addEventListener("animationend", e => { if (e.target === app) app.classList.remove("enter"); });
})();
addEventListener("pagereveal", e => { if (!e.viewTransition) return; const r = document.documentElement; r.classList.add("vt"); e.viewTransition.finished.finally(() => r.classList.remove("vt")); });
addEventListener("pageswap", () => { try { sessionStorage.setItem("tablee_from", location.pathname.split("/").filter(Boolean).pop()); } catch (e) {} });
// ---- mode soirée : un bouton pour revenir au classement depuis le jeu en cours
(() => {
  let so = null; try { so = JSON.parse(localStorage.getItem("tablee_soiree") || "null"); } catch (e) {}
  const f = location.pathname.split("/").filter(Boolean).pop();
  if (!so || !so.so || !so.so.active || !so.so.pending || so.so.pending.f !== f) return;
  const a = document.createElement("a"); a.href = "../soiree/"; a.id = "sopill";
  a.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3h10v5a5 5 0 0 1-10 0z" fill="currentColor"/><path d="M7 5H4a3 3 0 0 0 3 4M17 5h3a3 3 0 0 1-3 4" fill="none" stroke="currentColor" stroke-width="1.8"/><rect x="10.5" y="13" width="3" height="4" fill="currentColor"/><rect x="7" y="17" width="10" height="3" rx="1" fill="currentColor"/></svg><span>Soirée · jeu ${so.so.i + 1}/${so.so.prog.length}</span><b>Terminer ›</b>`;
  document.body.appendChild(a);
})();
