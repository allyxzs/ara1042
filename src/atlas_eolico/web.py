"""Trilingual web page for ARA 1042 (EN default, PT, ES).

Dark premium wind-map dashboard, blue accent. Hero component: a
clickable grid of wind regions over an animated wind field; clicking a
region opens its wind/farm record card. No external assets, no CDN.
"""

PAGINA = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 1042 · Wind Energy Atlas</title>
<style>
  * { box-sizing: border-box; }
  body { margin:0; font-family: "Segoe UI", system-ui, sans-serif; color:#e8f4ff;
    background: radial-gradient(1100px 600px at 85% -10%, #0b3a63 0%, transparent 60%),
                radial-gradient(900px 500px at -10% 110%, #082c4d 0%, transparent 55%),
                #06121f; min-height:100vh; }
  .wrap { max-width:1180px; margin:0 auto; padding:22px 18px 40px; }
  header { display:flex; flex-wrap:wrap; gap:14px; align-items:center;
    justify-content:space-between; }
  .brand { display:flex; gap:14px; align-items:center; flex-wrap:wrap; }
  .logo { width:54px; height:54px; border-radius:16px; display:grid; place-items:center;
    background:linear-gradient(145deg,#0ea5e9,#1d4ed8); box-shadow:0 10px 28px #0ea5e955; }
  h1 { margin:0; font-size:clamp(22px,4vw,32px); letter-spacing:.2px; }
  .sub { margin:2px 0 0; color:#9fd0f5; font-size:14px; }
  .langs { display:flex; gap:6px; background:#0a2238cc; border:1px solid #1e4a6e;
    padding:5px; border-radius:999px; }
  .langs button { border:0; cursor:pointer; padding:7px 16px; border-radius:999px;
    background:transparent; color:#9fd0f5; font-weight:700; font-size:13px; }
  .langs button.ativo { background:linear-gradient(90deg,#38bdf8,#2563eb); color:#fff; }
  .card { background:linear-gradient(160deg,#0b2742e6,#071a2ee6);
    border:1px solid #1e4a6e; border-radius:22px; padding:18px;
    box-shadow:0 18px 40px #00000055; backdrop-filter: blur(8px); }
  .controles { display:flex; flex-wrap:wrap; gap:16px; align-items:end; margin:20px 0 16px; }
  .campo { display:flex; flex-direction:column; gap:6px; flex:1 1 200px; }
  .campo label { font-size:12px; text-transform:uppercase; letter-spacing:.12em; color:#7fb3d9; }
  .campo input[type=search] { background:#081c30; border:1px solid #1e4a6e; color:#e8f4ff;
    border-radius:12px; padding:11px 14px; font-size:15px; width:100%; }
  .campo input[type=range] { width:100%; accent-color:#38bdf8; }
  .pilulas { display:flex; flex-wrap:wrap; gap:6px; }
  .pilulas button { border:1px solid #1e4a6e; cursor:pointer; padding:9px 15px;
    border-radius:999px; background:#081c30; color:#9fd0f5; font-weight:600; font-size:13px; }
  .pilulas button.ativo { background:linear-gradient(90deg,#38bdf8,#2563eb);
    color:#fff; border-color:transparent; }
  .resumo { display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr));
    gap:12px; margin-bottom:16px; }
  .numero { text-align:left; }
  .numero b { display:block; font-size:clamp(26px,4vw,38px); line-height:1.05;
    background:linear-gradient(90deg,#7dd3fc,#38bdf8); -webkit-background-clip:text;
    background-clip:text; color:transparent; }
  .numero span { color:#7fb3d9; font-size:12px; text-transform:uppercase; letter-spacing:.1em; }
  .grade { display:grid; grid-template-columns:minmax(0,2fr) minmax(260px,1fr); gap:16px; }
  @media (max-width:820px){ .grade{ grid-template-columns:1fr; } }
  .mapa { position:relative; height:430px; border-radius:16px; overflow:hidden;
    background:
      radial-gradient(420px 220px at 78% 22%, #0ea5e933, transparent 65%),
      radial-gradient(360px 200px at 24% 78%, #2563eb2e, transparent 65%),
      linear-gradient(150deg,#082a47,#051626);
    border:1px solid #16405f; }
  .mapa::before { content:""; position:absolute; inset:0;
    background-image:linear-gradient(#38bdf814 1px,transparent 1px),
                     linear-gradient(90deg,#38bdf814 1px,transparent 1px);
    background-size:44px 44px; }
  .rajada { position:absolute; height:2px; width:120px; border-radius:2px;
    background:linear-gradient(90deg,transparent,#7dd3fc88,transparent);
    animation: sopro 5s linear infinite; }
  @keyframes sopro { from{ transform:translateX(-140px);} to{ transform:translateX(1050px);} }
  .regiao { position:absolute; transform:translate(-50%,-50%); cursor:pointer;
    border:1px solid #38bdf866; color:#e8f4ff; text-align:center;
    background:radial-gradient(circle at 50% 35%, #38bdf855, #0b3a63cc 72%);
    border-radius:50%; display:flex; flex-direction:column; align-items:center;
    justify-content:center; padding:2px; transition:transform .15s, box-shadow .15s; }
  .regiao:hover, .regiao:focus-visible { transform:translate(-50%,-50%) scale(1.12);
    box-shadow:0 0 0 3px #38bdf888, 0 12px 26px #00000066; outline:none; }
  .regiao.sel { box-shadow:0 0 0 3px #7dd3fc, 0 0 34px #38bdf8aa; }
  .regiao b { font-size:15px; line-height:1; }
  .regiao small { font-size:9px; color:#bae6fd; max-width:76px; line-height:1.1; }
  @media (max-width:640px){ .regiao small{ display:none; } .mapa{ height:360px; } }
  .ficha h2 { margin:0 0 4px; font-size:24px; }
  .classe { display:inline-block; padding:4px 12px; border-radius:999px; font-size:12px;
    font-weight:700; background:#0ea5e933; color:#7dd3fc; border:1px solid #38bdf866; }
  .linhas { margin-top:14px; display:grid; gap:9px; }
  .linha { display:flex; justify-content:space-between; gap:12px; flex-wrap:wrap;
    border-bottom:1px dashed #1e4a6e; padding-bottom:7px; font-size:14px; }
  .linha span { color:#7fb3d9; } .linha b { color:#e8f4ff; }
  .dica, .vazio { color:#9fd0f5; font-size:14px; }
  .ranking { margin-top:16px; }
  .ranking ol { margin:10px 0 0; padding:0; list-style:none; display:grid; gap:8px; }
  .ranking li { display:flex; flex-wrap:wrap; gap:8px 14px; align-items:baseline;
    background:#081c30; border:1px solid #16405f; border-radius:14px; padding:10px 14px;
    cursor:pointer; }
  .ranking li:hover { border-color:#38bdf8; }
  .ranking .pos { color:#38bdf8; font-weight:800; }
  .ranking .nome { font-weight:700; flex:1 1 160px; }
  .ranking .meta { color:#9fd0f5; font-size:13px; }
  h3 { margin:0; font-size:15px; text-transform:uppercase; letter-spacing:.12em; color:#7fb3d9; }
  footer { margin-top:18px; color:#5f8fb5; font-size:13px; text-align:center; }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="brand">
      <div class="logo" aria-hidden="true">
        <svg width="34" height="34" viewBox="0 0 48 48" fill="none">
          <g stroke="#fff" stroke-width="3" stroke-linecap="round">
            <path d="M24 20 L24 5"/><path d="M24 20 L37 28"/><path d="M24 20 L11 28"/>
            <path d="M24 22 L24 44"/>
          </g><circle cx="24" cy="20" r="3.4" fill="#fff"/>
        </svg>
      </div>
      <div>
        <h1 data-i18n="title"></h1>
        <p class="sub" data-i18n="subtitle"></p>
      </div>
    </div>
    <nav class="langs" aria-label="Language">
      <button type="button" data-lang="en">EN</button>
      <button type="button" data-lang="pt">PT</button>
      <button type="button" data-lang="es">ES</button>
    </nav>
  </header>

  <section class="card controles">
    <div class="campo">
      <label for="busca" data-i18n="search_label"></label>
      <input id="busca" type="search" data-i18n-ph="search_placeholder">
    </div>
    <div class="campo">
      <label for="vento"><span data-i18n="min_wind"></span>:
        <b id="vento-valor">0.0 m/s</b></label>
      <input id="vento" type="range" min="0" max="11" step="0.1" value="0">
    </div>
    <div class="campo">
      <label data-i18n="sort_label"></label>
      <div class="pilulas" id="ordenar">
        <button type="button" data-ord="vento" data-i18n="sort_wind"></button>
        <button type="button" data-ord="capacidade" data-i18n="sort_capacity"></button>
        <button type="button" data-ord="parques" data-i18n="sort_farms"></button>
        <button type="button" data-ord="nome" data-i18n="sort_name"></button>
      </div>
    </div>
  </section>

  <section class="resumo" id="resumo"></section>

  <div class="grade">
    <section class="card">
      <h3 data-i18n="map_title"></h3>
      <div class="mapa" id="mapa" style="margin-top:12px"></div>
      <p class="dica" data-i18n="select_hint"></p>
    </section>
    <section class="card ficha" id="ficha"></section>
  </div>

  <section class="card ranking">
    <h3 data-i18n="ranking_title"></h3>
    <ol id="ranking"></ol>
  </section>

  <footer data-i18n="fictional_note"></footer>
</div>

<script>
"use strict";
const I18N = {
  "en": {
    "title": "ARA 1042 · Wind Energy Atlas",
    "subtitle": "Wind regions, farms and capacity on one local map",
    "search_label": "Search region",
    "search_placeholder": "Type a region name…",
    "min_wind": "Minimum mean wind",
    "sort_label": "Sort by",
    "sort_wind": "Wind",
    "sort_capacity": "Capacity",
    "sort_farms": "Wind farms",
    "sort_name": "Name",
    "map_title": "Wind map",
    "select_hint": "Click a region on the map to open its record card.",
    "ranking_title": "Ranking",
    "regions": "Regions",
    "farms": "Wind farms",
    "capacity": "Capacity (MW)",
    "turbines": "Turbines",
    "mean_wind": "Mean wind",
    "annual_energy": "Est. energy / year",
    "best_region": "Windiest region",
    "direction": "Prevailing direction",
    "capacity_factor": "Capacity factor",
    "class_weak": "Weak wind",
    "class_moderate": "Moderate wind",
    "class_good": "Good wind",
    "class_excellent": "Excellent wind",
    "no_results": "No region matches this search and wind filter.",
    "error": "Something went wrong loading the atlas data.",
    "fictional_note": "Fictional demonstration data — this is not an official wind atlas. Everything runs locally on 127.0.0.1:10420."
  },
  "pt": {
    "title": "ARA 1042 · Atlas de Energia Eólica",
    "subtitle": "Regiões de vento, parques e capacidade num mapa local",
    "search_label": "Buscar região",
    "search_placeholder": "Digite o nome de uma região…",
    "min_wind": "Vento médio mínimo",
    "sort_label": "Ordenar por",
    "sort_wind": "Vento",
    "sort_capacity": "Capacidade",
    "sort_farms": "Parques eólicos",
    "sort_name": "Nome",
    "map_title": "Mapa de ventos",
    "select_hint": "Clique numa região do mapa para abrir a ficha dela.",
    "ranking_title": "Ranking",
    "regions": "Regiões",
    "farms": "Parques eólicos",
    "capacity": "Capacidade (MW)",
    "turbines": "Turbinas",
    "mean_wind": "Vento médio",
    "annual_energy": "Energia est. / ano",
    "best_region": "Região mais ventosa",
    "direction": "Direção predominante",
    "capacity_factor": "Fator de capacidade",
    "class_weak": "Vento fraco",
    "class_moderate": "Vento moderado",
    "class_good": "Vento bom",
    "class_excellent": "Vento excelente",
    "no_results": "Nenhuma região combina com essa busca e filtro de vento.",
    "error": "Algo deu errado ao carregar os dados do atlas.",
    "fictional_note": "Dados fictícios de demonstração — não é um atlas eólico oficial. Tudo roda localmente em 127.0.0.1:10420."
  },
  "es": {
    "title": "ARA 1042 · Atlas de Energía Eólica",
    "subtitle": "Regiones de viento, parques y capacidad en un mapa local",
    "search_label": "Buscar región",
    "search_placeholder": "Escribe el nombre de una región…",
    "min_wind": "Viento medio mínimo",
    "sort_label": "Ordenar por",
    "sort_wind": "Viento",
    "sort_capacity": "Capacidad",
    "sort_farms": "Parques eólicos",
    "sort_name": "Nombre",
    "map_title": "Mapa de vientos",
    "select_hint": "Haz clic en una región del mapa para abrir su ficha.",
    "ranking_title": "Clasificación",
    "regions": "Regiones",
    "farms": "Parques eólicos",
    "capacity": "Capacidad (MW)",
    "turbines": "Turbinas",
    "mean_wind": "Viento medio",
    "annual_energy": "Energía est. / año",
    "best_region": "Región más ventosa",
    "direction": "Dirección predominante",
    "capacity_factor": "Factor de capacidad",
    "class_weak": "Viento débil",
    "class_moderate": "Viento moderado",
    "class_good": "Viento bueno",
    "class_excellent": "Viento excelente",
    "no_results": "Ninguna región coincide con esa búsqueda y filtro de viento.",
    "error": "Algo salió mal al cargar los datos del atlas.",
    "fictional_note": "Datos ficticios de demostración — no es un atlas eólico oficial. Todo funciona localmente en 127.0.0.1:10420."
  }
};
const HTML_LANG = { en: "en", pt: "pt-BR", es: "es" };
const estado = {
  lang: localStorage.getItem("ara1042-lang") || "en",
  busca: "", ventoMin: 0, ordenar: "vento",
  selecionada: null, dados: null
};
if (!I18N[estado.lang]) estado.lang = "en";
const $ = (s) => document.querySelector(s);
const t = (k) => I18N[estado.lang][k] || k;
const fmt = (n) => n.toLocaleString(HTML_LANG[estado.lang]);

function aplicarIdioma() {
  document.documentElement.lang = HTML_LANG[estado.lang];
  document.title = t("title");
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    el.textContent = t(el.dataset.i18n);
  });
  document.querySelectorAll("[data-i18n-ph]").forEach((el) => {
    el.placeholder = t(el.dataset.i18nPh);
  });
  document.querySelectorAll(".langs button").forEach((b) => {
    b.classList.toggle("ativo", b.dataset.lang === estado.lang);
  });
  localStorage.setItem("ara1042-lang", estado.lang);
  render();
}

function el(tag, cls, texto) {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (texto !== undefined) n.textContent = texto;
  return n;
}

function render() {
  document.querySelectorAll("#ordenar button").forEach((b) => {
    b.classList.toggle("ativo", b.dataset.ord === estado.ordenar);
  });
  $("#vento-valor").textContent =
    estado.ventoMin.toFixed(1).replace(".", estado.lang === "en" ? "." : ",") + " m/s";
  const dados = estado.dados;
  const resumo = $("#resumo"), mapa = $("#mapa"),
        ficha = $("#ficha"), ranking = $("#ranking");
  resumo.replaceChildren(); mapa.replaceChildren();
  ficha.replaceChildren(); ranking.replaceChildren();
  // Animated wind streaks behind the region grid.
  [[12,0],[30,1.6],[52,0.8],[70,2.4],[86,1.1]].forEach(([top, atraso]) => {
    const r = el("div", "rajada");
    r.style.top = top + "%"; r.style.left = "0";
    r.style.animationDelay = atraso + "s";
    mapa.appendChild(r);
  });
  if (!dados) return;
  const r = dados.resumo;
  [[fmt(r.regioes), t("regions")], [fmt(r.parques), t("farms")],
   [fmt(r.capacidade_mw), t("capacity")], [fmt(r.turbinas), t("turbines")],
   [r.vento_medio_ms.toFixed(2) + " m/s", t("mean_wind")],
   [fmt(Math.round(r.energia_anual_gwh)) + " GWh", t("annual_energy")],
   [r.melhor_regiao || "—", t("best_region")]
  ].forEach(([valor, rotulo]) => {
    const c = el("div", "card numero");
    c.append(el("b", "", valor), el("span", "", rotulo));
    resumo.appendChild(c);
  });
  if (!dados.regioes.length) {
    ficha.appendChild(el("p", "vazio", t("no_results")));
    return;
  }
  if (!dados.regioes.some((x) => x.id === estado.selecionada)) {
    estado.selecionada = dados.regioes[0].id;
  }
  dados.regioes.forEach((reg) => {
    const tam = 52 + Math.round((reg.vento_ms - 5) * 7);
    const b = el("button", "regiao" + (reg.id === estado.selecionada ? " sel" : ""));
    b.type = "button";
    b.style.left = reg.x + "%"; b.style.top = reg.y + "%";
    b.style.width = tam + "px"; b.style.height = tam + "px";
    b.title = reg.nome;
    b.append(el("b", "", reg.vento_ms.toFixed(1)), el("small", "", reg.nome));
    b.addEventListener("click", () => { estado.selecionada = reg.id; render(); });
    mapa.appendChild(b);
  });
  const sel = dados.regioes.find((x) => x.id === estado.selecionada);
  ficha.append(el("h2", "", sel.nome),
               el("span", "classe", t("class_" + sel.classe)));
  const linhas = el("div", "linhas");
  [[t("mean_wind"), sel.vento_ms.toFixed(1) + " m/s"],
   [t("farms"), fmt(sel.parques)],
   [t("capacity"), fmt(sel.capacidade_mw) + " MW"],
   [t("turbines"), fmt(sel.turbinas)],
   [t("capacity_factor"), Math.round(sel.fator_capacidade * 100) + "%"],
   [t("annual_energy"), fmt(Math.round(sel.energia_anual_gwh)) + " GWh"],
   [t("direction"), sel.direcao]
  ].forEach(([rotulo, valor]) => {
    const l = el("div", "linha");
    l.append(el("span", "", rotulo), el("b", "", valor));
    linhas.appendChild(l);
  });
  ficha.appendChild(linhas);
  dados.regioes.forEach((reg, i) => {
    const li = el("li");
    li.append(el("span", "pos", "#" + (i + 1)),
              el("span", "nome", reg.nome),
              el("span", "meta", reg.vento_ms.toFixed(1) + " m/s · " +
                 fmt(reg.parques) + " " + t("farms").toLowerCase() + " · " +
                 fmt(reg.capacidade_mw) + " MW"));
    li.addEventListener("click", () => { estado.selecionada = reg.id; render(); });
    ranking.appendChild(li);
  });
}

async function carregar() {
  try {
    const resp = await fetch("/api/mapear", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ busca: estado.busca,
                             vento_min: estado.ventoMin,
                             ordenar: estado.ordenar })
    });
    if (!resp.ok) throw new Error(resp.status);
    estado.dados = await resp.json();
  } catch (e) {
    estado.dados = null;
    $("#ficha").replaceChildren(el("p", "vazio", t("error")));
    return;
  }
  render();
}

document.querySelectorAll(".langs button").forEach((b) => {
  b.addEventListener("click", () => { estado.lang = b.dataset.lang; aplicarIdioma(); });
});
let temporizador;
$("#busca").addEventListener("input", (e) => {
  estado.busca = e.target.value;
  clearTimeout(temporizador);
  temporizador = setTimeout(carregar, 180);
});
$("#vento").addEventListener("input", (e) => {
  estado.ventoMin = parseFloat(e.target.value);
  render();
  clearTimeout(temporizador);
  temporizador = setTimeout(carregar, 180);
});
document.querySelectorAll("#ordenar button").forEach((b) => {
  b.addEventListener("click", () => { estado.ordenar = b.dataset.ord; carregar(); });
});
aplicarIdioma();
carregar();
</script>
</body>
</html>
"""
