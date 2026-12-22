function avPh(nm){try{if(!window.__ph)window.__ph=JSON.parse(localStorage.getItem("tablee_photos")||"{}");var u=window.__ph[nm];return u?";background:url("+u+") center/cover;color:transparent":""}catch(e){return""}}
/* réglages généraux, appliqués avant l'affichage pour éviter tout clignotement */
(function(){var R={son:1,vib:1,theme:"auto",taille:"m",calme:0,saison:1};try{Object.assign(R,JSON.parse(localStorage.getItem("tablee_reglages")||"{}"))}catch(e){}window.REG=R;
window.applyReg=function(){var h=document.documentElement;if(R.theme==="auto")h.removeAttribute("data-theme");else h.setAttribute("data-theme",R.theme);h.setAttribute("data-taille",R.taille);h.classList.toggle("calme",!!R.calme)};applyReg();
var A=window.AudioScheduledSourceNode&&AudioScheduledSourceNode.prototype;if(A){var st=A.start,sp=A.stop;A.start=function(){if(!R.son){this.__m=1;return}return st.apply(this,arguments)};A.stop=function(){if(this.__m)return;return sp.apply(this,arguments)}}})();
