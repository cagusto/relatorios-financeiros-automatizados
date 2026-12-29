"""Gera o dashboard HTML interativo (estilo Power BI) a partir do CSV limpo.

Uso:
    python powerbi/gerar_dashboard_html.py
    python powerbi/gerar_dashboard_html.py --entrada exemplos/transacoes_limpos.csv

O arquivo gerado (powerbi/dashboard.html) é único, offline e sem CDN:
os dados vão embutidos como JSON e os gráficos são SVG desenhados com
JavaScript puro.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

TEMPLATE = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Relatório Financeiro — Visão Geral</title>
<style>
  :root{
    --navy:#0f2a43; --navy2:#16395c; --teal:#0e7c7b; --teal-soft:#e3f2f1;
    --amber:#e8a13a; --red:#c0504d; --green:#1e9e6a;
    --bg:#eef1f5; --card:#ffffff; --ink:#1c2b3a; --muted:#6b7a8d;
    --line:#e2e8f0; --radius:14px;
    --shadow:0 1px 2px rgba(15,42,67,.06),0 8px 24px rgba(15,42,67,.07);
  }
  *{box-sizing:border-box;margin:0;padding:0}
  body{font-family:"Segoe UI",system-ui,-apple-system,Roboto,Helvetica,Arial,sans-serif;
       background:var(--bg);color:var(--ink);}
  .layout{display:flex;min-height:100vh}
  /* ---------- barra lateral (estilo Power BI) ---------- */
  aside{width:228px;flex:0 0 228px;background:linear-gradient(180deg,var(--navy),var(--navy2));
        color:#dbe7f3;padding:26px 20px;display:flex;flex-direction:column;gap:26px}
  .brand{display:flex;align-items:center;gap:11px}
  .brand .mark{width:38px;height:38px;border-radius:10px;background:var(--teal);
    display:grid;place-items:center;font-weight:800;color:#fff;font-size:19px}
  .brand b{color:#fff;font-size:15px;line-height:1.25;display:block}
  .brand span{font-size:11.5px;color:#9db4ca}
  nav{display:flex;flex-direction:column;gap:4px}
  nav a{color:#c7d7e8;text-decoration:none;padding:10px 12px;border-radius:9px;
        font-size:13.5px;display:flex;gap:10px;align-items:center}
  nav a.active{background:rgba(255,255,255,.12);color:#fff;font-weight:600}
  nav a:hover{background:rgba(255,255,255,.07)}
  .side-foot{margin-top:auto;font-size:11.5px;color:#8fa8bf;line-height:1.55;
             border-top:1px solid rgba(255,255,255,.14);padding-top:16px}
  /* ---------- conteúdo ---------- */
  main{flex:1;padding:28px 32px 40px;max-width:1380px;margin:0 auto;width:100%}
  header{display:flex;justify-content:space-between;align-items:flex-end;gap:20px;flex-wrap:wrap}
  h1{font-size:27px;letter-spacing:-.02em;color:var(--navy)}
  .headline{margin-top:6px;font-size:15px;color:var(--muted);max-width:760px;line-height:1.5}
  .headline b{color:var(--teal)}
  .filters{display:flex;gap:10px;flex-wrap:wrap}
  .filters label{font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;
                 color:var(--muted);display:block;margin-bottom:5px}
  select{appearance:none;background:var(--card) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6'%3E%3Cpath d='M1 1l4 4 4-4' stroke='%236b7a8d' fill='none' stroke-width='1.6'/%3E%3C/svg%3E") no-repeat right 12px center;
    border:1px solid var(--line);border-radius:9px;padding:9px 34px 9px 12px;
    font:inherit;font-size:13.5px;color:var(--ink);box-shadow:var(--shadow);cursor:pointer}
  /* ---------- KPIs ---------- */
  .kpis{display:grid;grid-template-columns:repeat(6,1fr);gap:16px;margin:24px 0 16px}
  .kpi{background:var(--card);border-radius:var(--radius);box-shadow:var(--shadow);
       padding:18px 18px 16px;border-top:4px solid var(--teal);position:relative}
  .kpi.amber{border-top-color:var(--amber)} .kpi.navy{border-top-color:var(--navy)}
  .kpi.red{border-top-color:var(--red)} .kpi.green{border-top-color:var(--green)}
  .kpi .label{font-size:11px;font-weight:700;letter-spacing:.07em;text-transform:uppercase;color:var(--muted)}
  .kpi .value{font-size:25px;font-weight:800;letter-spacing:-.02em;margin:7px 0 4px;color:var(--navy);
              font-variant-numeric:tabular-nums;white-space:nowrap}
  .kpi .sub{font-size:12px;color:var(--muted);line-height:1.45}
  .kpi .sub b{color:var(--ink)}
  /* ---------- cards / gráficos ---------- */
  .grid{display:grid;grid-template-columns:1.9fr 1fr;gap:16px}
  .grid2{display:grid;grid-template-columns:1fr 1.9fr;gap:16px;margin-top:16px}
  .card{background:var(--card);border-radius:var(--radius);box-shadow:var(--shadow);padding:20px 22px}
  .card h2{font-size:15.5px;color:var(--navy);letter-spacing:-.01em}
  .card .desc{font-size:12.5px;color:var(--muted);margin:4px 0 14px;line-height:1.5}
  .legend{display:flex;gap:18px;font-size:12px;color:var(--muted);margin-bottom:8px;flex-wrap:wrap}
  .legend i{width:11px;height:11px;border-radius:3px;display:inline-block;margin-right:6px;vertical-align:-1px}
  svg{width:100%;height:auto;display:block}
  .axis{font-size:11px;fill:var(--muted)} .gridline{stroke:var(--line);stroke-width:1}
  .bar-e{fill:var(--teal)} .bar-s{fill:#d9a05b} .line-saldo{fill:none;stroke:var(--navy);stroke-width:2.6}
  .dot{fill:#fff;stroke:var(--navy);stroke-width:2.4}
  .tooltip{position:fixed;pointer-events:none;background:var(--navy);color:#fff;font-size:12.5px;
    padding:9px 12px;border-radius:9px;box-shadow:0 10px 26px rgba(15,42,67,.3);opacity:0;
    transition:opacity .12s;z-index:20;line-height:1.55;font-variant-numeric:tabular-nums}
  /* donut + barras de categoria */
  .donut-wrap{display:flex;align-items:center;gap:18px}
  .donut-legend{font-size:12.5px;display:flex;flex-direction:column;gap:8px;min-width:0}
  .donut-legend div{display:flex;align-items:center;gap:8px;white-space:nowrap}
  .donut-legend i{width:11px;height:11px;border-radius:3px;flex:0 0 11px}
  .donut-legend b{margin-left:auto;padding-left:14px;font-variant-numeric:tabular-nums}
  .cat-row{display:grid;grid-template-columns:150px 1fr 118px;gap:12px;align-items:center;
           padding:8px 0;border-bottom:1px solid var(--line);font-size:13px}
  .cat-row:last-child{border-bottom:none}
  .cat-track{background:#edf1f6;border-radius:99px;height:10px;overflow:hidden}
  .cat-fill{height:100%;border-radius:99px}
  .cat-val{text-align:right;font-variant-numeric:tabular-nums}
  .cat-val span{color:var(--muted);font-size:11.5px}
  /* insights */
  .insights{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:16px}
  .insight{background:linear-gradient(160deg,#fff, #f7fafb);border:1px solid var(--line);
           border-left:4px solid var(--teal);border-radius:var(--radius);padding:18px;box-shadow:var(--shadow)}
  .insight .tag{font-size:10.5px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--teal)}
  .insight p{font-size:13.5px;line-height:1.6;margin-top:8px}
  .insight p b{color:var(--navy)}
  footer{margin-top:22px;font-size:12px;color:var(--muted);line-height:1.6}
  @media(max-width:1100px){.kpis{grid-template-columns:repeat(3,1fr)}
    .grid,.grid2{grid-template-columns:1fr}.insights{grid-template-columns:repeat(2,1fr)}}
  @media(max-width:760px){aside{display:none}.kpis{grid-template-columns:repeat(2,1fr)}
    main{padding:20px 16px 32px}.insights{grid-template-columns:1fr}}
</style>
</head>
<body>
<div class="layout">
  <aside>
    <div class="brand"><div class="mark">R$</div>
      <div><b>Relatório<br>Financeiro</b><span>Pequeno negócio</span></div></div>
    <nav>
      <a href="#" class="active">▦&ensp;Visão geral</a>
      <a href="#categorias">▤&ensp;Categorias</a>
      <a href="#evolucao">↗&ensp;Evolução mensal</a>
      <a href="#insights">✦&ensp;Insights</a>
    </nav>
    <div class="side-foot">Dados de exemplo gerados pelo pipeline do projeto.<br>
      Atualizado a partir de <b style="color:#dbe7f3">transacoes_limpos.csv</b>.</div>
  </aside>

  <main>
    <header>
      <div>
        <h1>Como está a saúde financeira do negócio?</h1>
        <p class="headline" id="headline"></p>
      </div>
      <div class="filters">
        <div><label for="f-periodo">Período</label>
          <select id="f-periodo">
            <option value="all">Ano todo</option>
            <option value="h1">1º semestre</option>
            <option value="h2">2º semestre</option>
            <option value="q1">1º trimestre</option><option value="q2">2º trimestre</option>
            <option value="q3">3º trimestre</option><option value="q4">4º trimestre</option>
          </select></div>
        <div><label for="f-categoria">Categoria</label>
          <select id="f-categoria"><option value="all">Todas as categorias</option></select></div>
      </div>
    </header>

    <section class="kpis" id="kpis"></section>

    <section class="grid" id="evolucao">
      <div class="card">
        <h2>Evolução mensal — entradas, saídas e saldo</h2>
        <p class="desc">Barras mostram o movimento de cada mês; a linha é o saldo do mês.
           Passe o mouse para ver os valores.</p>
        <div class="legend">
          <span><i style="background:var(--teal)"></i>Entradas</span>
          <span><i style="background:#d9a05b"></i>Saídas</span>
          <span><i style="background:var(--navy);border-radius:99px;height:4px;vertical-align:3px"></i>Saldo do mês</span>
        </div>
        <div id="chart-monthly"></div>
      </div>
      <div class="card">
        <h2>Para onde vai o dinheiro?</h2>
        <p class="desc">Participação de cada categoria nas saídas do período.</p>
        <div class="donut-wrap"><div id="chart-donut"></div>
          <div class="donut-legend" id="donut-legend"></div></div>
      </div>
    </section>

    <section class="grid2" id="categorias">
      <div class="card">
        <h2>Leitura rápida</h2>
        <p class="desc">O que os números estão dizendo, sem rodeio.</p>
        <div id="quick-read" style="font-size:13.5px;line-height:1.75"></div>
      </div>
      <div class="card">
        <h2>Saídas por categoria</h2>
        <p class="desc">Do maior para o menor gasto — é aqui que mora a oportunidade de economizar.</p>
        <div id="cat-bars"></div>
      </div>
    </section>

    <section class="insights" id="insights"></section>

    <footer>Dashboard gerado automaticamente pelo projeto <b>relatorios-financeiros-automatizados</b> —
      os mesmos dados e medidas estão no kit Power BI (tema, DAX e Power Query) nesta pasta.
      Valores de exemplo, sem dados reais.</footer>
  </main>
</div>
<div class="tooltip" id="tooltip"></div>

<script>
const DATA = __DATA__;
const MESES = ["jan","fev","mar","abr","mai","jun","jul","ago","set","out","nov","dez"];
const PALETTE = ["#0e7c7b","#16395c","#e8a13a","#5b8db8","#c0504d","#7a6fb0","#3aa17e","#b08968"];
const brl = v => v.toLocaleString("pt-BR",{style:"currency",currency:"BRL",maximumFractionDigits:0});
const brl2 = v => v.toLocaleString("pt-BR",{style:"currency",currency:"BRL"});
const pct = v => (v*100).toLocaleString("pt-BR",{maximumFractionDigits:1}) + "%";
const tooltip = document.getElementById("tooltip");
function showTip(html, ev){ tooltip.innerHTML = html; tooltip.style.opacity = 1;
  tooltip.style.left = (ev.clientX + 14) + "px"; tooltip.style.top = (ev.clientY + 14) + "px"; }
function hideTip(){ tooltip.style.opacity = 0; }

const catSelect = document.getElementById("f-categoria");
[...new Set(DATA.map(d => d.categoria))].sort().forEach(c => {
  const o = document.createElement("option"); o.value = c; o.textContent = c; catSelect.appendChild(o);
});

function filtered(){
  const p = document.getElementById("f-periodo").value;
  const cat = catSelect.value;
  const ranges = {all:[1,12],h1:[1,6],h2:[7,12],q1:[1,3],q2:[4,6],q3:[7,9],q4:[10,12]};
  const [a,b] = ranges[p];
  return DATA.filter(d => { const m = +d.data.slice(5,7);
    return m >= a && m <= b && (cat === "all" || d.categoria === cat); });
}

function aggregate(rows){
  const entradas = rows.filter(r => r.valor > 0);
  const saidas = rows.filter(r => r.valor < 0);
  const totE = entradas.reduce((s,r) => s + r.valor, 0);
  const totS = -saidas.reduce((s,r) => s + r.valor, 0);
  const months = {};
  rows.forEach(r => { const m = r.data.slice(0,7);
    months[m] = months[m] || {mes:m, entradas:0, saidas:0};
    if (r.valor > 0) months[m].entradas += r.valor; else months[m].saidas += -r.valor; });
  const monthly = Object.values(months).sort((x,y) => x.mes.localeCompare(y.mes))
    .map(m => ({...m, saldo: m.entradas - m.saidas}));
  const cats = {};
  saidas.forEach(r => cats[r.categoria] = (cats[r.categoria] || 0) - r.valor);
  const categories = Object.entries(cats).map(([categoria,total]) => ({categoria,total}))
    .sort((x,y) => y.total - x.total);
  const best = monthly.length ? monthly.reduce((a,m) => m.saldo > a.saldo ? m : a) : null;
  const worst = monthly.length ? monthly.reduce((a,m) => m.saldo < a.saldo ? m : a) : null;
  return {totE, totS, saldo: totE - totS, margem: totE ? (totE - totS)/totE : 0,
    ticket: entradas.length ? totE/entradas.length : 0, n: rows.length,
    monthly, categories, best, worst};
}
const mesLabel = m => MESES[+m.slice(5,7)-1] + "/" + m.slice(2,4);

function renderKpis(a){
  const cards = [
    ["Entradas", brl(a.totE), `<b>${a.n}</b> transações no período`, ""],
    ["Saídas", brl(a.totS), `${pct(a.totE ? a.totS/a.totE : 0)} do que entrou`, "amber"],
    ["Saldo", brl(a.saldo), a.saldo >= 0 ? "sobrou dinheiro no período" : "faltou dinheiro no período",
      a.saldo >= 0 ? "green" : "red"],
    ["Margem", pct(a.margem), "de cada R$ 100 que entram, sobram " +
      brl(a.margem*100).replace("R$","R$ "), "navy"],
    ["Ticket médio", brl2(a.ticket), "por entrada registrada", ""],
    ["Melhor mês", a.best ? mesLabel(a.best.mes) : "—",
      a.best ? `saldo de <b>${brl(a.best.saldo)}</b>` : "", "green"],
  ];
  document.getElementById("kpis").innerHTML = cards.map(([l,v,s,c]) =>
    `<div class="kpi ${c}"><div class="label">${l}</div><div class="value">${v}</div>
     <div class="sub">${s}</div></div>`).join("");
  document.getElementById("headline").innerHTML =
    `No período selecionado entraram <b>${brl(a.totE)}</b>, saíram <b>${brl(a.totS)}</b> e ` +
    (a.saldo >= 0 ? `sobraram <b>${brl(a.saldo)}</b> — margem de <b>${pct(a.margem)}</b>.`
                  : `o saldo ficou negativo em <b>${brl(a.saldo)}</b>.`);
}

function renderMonthly(a){
  const W = 820, H = 340, pad = {l:64, r:16, t:14, b:36};
  const iw = W - pad.l - pad.r, ih = H - pad.t - pad.b;
  const max = Math.max(1, ...a.monthly.flatMap(m => [m.entradas, m.saidas, m.saldo]));
  const min = Math.min(0, ...a.monthly.map(m => m.saldo));
  const y = v => pad.t + ih - (v - min) / (max - min) * ih;
  const step = iw / Math.max(a.monthly.length, 1), bw = Math.min(26, step * 0.32);
  let s = `<svg viewBox="0 0 ${W} ${H}" role="img">`;
  for (let i = 0; i <= 4; i++){ const v = min + (max-min)*i/4, yy = y(v);
    s += `<line class="gridline" x1="${pad.l}" x2="${W-pad.r}" y1="${yy}" y2="${yy}"/>
          <text class="axis" x="${pad.l-8}" y="${yy+4}" text-anchor="end">${(v/1000).toFixed(0)}k</text>`; }
  const pts = [];
  a.monthly.forEach((m,i) => { const cx = pad.l + step*i + step/2;
    s += `<rect class="bar-e" x="${cx-bw-2}" y="${y(m.entradas)}" width="${bw}" height="${y(0)-y(m.entradas)}" rx="4"/>
          <rect class="bar-s" x="${cx+2}" y="${y(m.saidas)}" width="${bw}" height="${y(0)-y(m.saidas)}" rx="4"/>
          <text class="axis" x="${cx}" y="${H-12}" text-anchor="middle">${mesLabel(m.mes)}</text>
          <rect x="${pad.l+step*i}" y="${pad.t}" width="${step}" height="${ih}" fill="transparent"
            data-tip="<b>${mesLabel(m.mes)}</b><br>Entradas: ${brl(m.entradas)}<br>Saídas: ${brl(m.saidas)}<br>Saldo: ${brl(m.saldo)}"/>`;
    pts.push([cx, y(m.saldo)]); });
  if (pts.length > 1)
    s += `<polyline class="line-saldo" points="${pts.map(p => p.join(",")).join(" ")}"/>`;
  pts.forEach(p => s += `<circle class="dot" cx="${p[0]}" cy="${p[1]}" r="4.5"/>`);
  document.getElementById("chart-monthly").innerHTML = s + "</svg>";
  document.querySelectorAll("#chart-monthly [data-tip]").forEach(el => {
    el.addEventListener("mousemove", ev => showTip(el.dataset.tip, ev));
    el.addEventListener("mouseleave", hideTip); });
}

function renderDonut(a){
  const total = a.categories.reduce((s,c) => s + c.total, 0) || 1;
  const R = 92, r = 58, C = 110; let ang = -Math.PI/2, s = "";
  a.categories.forEach((c,i) => { const frac = c.total/total, a2 = ang + frac*Math.PI*2;
    const large = frac > 0.5 ? 1 : 0;
    const p = (rad,an) => `${C + rad*Math.cos(an)},${C + rad*Math.sin(an)}`;
    s += `<path d="M${p(R,ang)} A${R},${R} 0 ${large} 1 ${p(R,a2)} L${p(r,a2)} A${r},${r} 0 ${large} 0 ${p(r,ang)} Z"
           fill="${PALETTE[i % PALETTE.length]}" stroke="#fff" stroke-width="2"
           data-tip="<b>${c.categoria}</b><br>${brl(c.total)} · ${pct(frac)} das saídas"/>`;
    ang = a2; });
  document.getElementById("chart-donut").innerHTML =
    `<svg viewBox="0 0 220 220" style="width:210px">${s}
     <text x="${C}" y="${C-4}" text-anchor="middle" font-size="13" fill="#6b7a8d">Saídas</text>
     <text x="${C}" y="${C+20}" text-anchor="middle" font-size="19" font-weight="800" fill="#0f2a43">${brl(total)}</text></svg>`;
  document.getElementById("donut-legend").innerHTML = a.categories.map((c,i) =>
    `<div><i style="background:${PALETTE[i % PALETTE.length]}"></i>${c.categoria}
     <b>${pct(c.total/total)}</b></div>`).join("");
  document.querySelectorAll("#chart-donut [data-tip]").forEach(el => {
    el.addEventListener("mousemove", ev => showTip(el.dataset.tip, ev));
    el.addEventListener("mouseleave", hideTip); });
}

function renderCategories(a){
  const total = a.categories.reduce((s,c) => s + c.total, 0) || 1;
  const max = a.categories.length ? a.categories[0].total : 1;
  document.getElementById("cat-bars").innerHTML = a.categories.map((c,i) =>
    `<div class="cat-row"><div>${c.categoria}</div>
     <div class="cat-track"><div class="cat-fill" style="width:${c.total/max*100}%;
       background:${PALETTE[i % PALETTE.length]}"></div></div>
     <div class="cat-val"><b>${brl(c.total)}</b> <span>${pct(c.total/total)}</span></div></div>`).join("");
}

function renderInsights(a){
  const top = a.categories[0], top3 = a.categories.slice(0,3)
    .reduce((s,c) => s + c.total, 0);
  const half = Math.floor(a.monthly.length/2);
  const avg = arr => arr.length ? arr.reduce((s,m) => s + m.entradas, 0)/arr.length : 0;
  const trend = half ? (avg(a.monthly.slice(half)) - avg(a.monthly.slice(0,half))) /
    (avg(a.monthly.slice(0,half)) || 1) : 0;
  const fixas = a.categories.filter(c => ["Aluguel","Folha de pagamento","Software"]
    .includes(c.categoria)).reduce((s,c) => s + c.total, 0);
  const items = [
    ["Tendência", trend >= 0
      ? `As entradas estão <b>subindo ${pct(Math.abs(trend))}</b> na segunda metade do período contra a primeira — o negócio está ganhando ritmo.`
      : `As entradas <b>caíram ${pct(Math.abs(trend))}</b> na segunda metade do período. Vale investigar o que mudou antes que vire problema.`],
    ["Maior gasto", top
      ? `<b>${top.categoria}</b> é a maior saída: <b>${brl(top.total)}</b> (${pct(top.total/(a.totS||1))} de tudo que saiu). As 3 maiores categorias somam ${pct(top3/(a.totS||1))} das saídas.`
      : "Sem saídas no período selecionado."],
    ["Melhor e pior mês", a.best
      ? `O melhor mês foi <b>${mesLabel(a.best.mes)}</b> (saldo de ${brl(a.best.saldo)}); o mais apertado, <b>${mesLabel(a.worst.mes)}</b> (${brl(a.worst.saldo)}). Entender essa diferença é a chave do próximo passo.`
      : "Sem meses no período selecionado."],
    ["Saúde da margem", `Margem de <b>${pct(a.margem)}</b> ${a.margem >= 0.2
      ? "é saudável para um pequeno negócio — há folga para investir ou formar reserva."
      : a.margem >= 0 ? "está apertada — qualquer imprevisto vira dívida. Prioridade: cortar custo fixo ou subir preço."
      : "negativa: o negócio gastou mais do que faturou no período."}
      Custos fixos (aluguel, folha, software) somam <b>${brl(fixas)}</b>.`],
  ];
  document.getElementById("insights").innerHTML = items.map(([t,p]) =>
    `<div class="insight"><div class="tag">${t}</div><p>${p}</p></div>`).join("");
  document.getElementById("quick-read").innerHTML =
    `• Entraram <b>${brl(a.totE)}</b> e saíram <b>${brl(a.totS)}</b>.<br>` +
    `• Sobraram <b>${brl(a.saldo)}</b> (${pct(a.margem)} de margem).<br>` +
    (top ? `• Maior gasto: <b>${top.categoria}</b>, ${brl(top.total)}.<br>` : "") +
    (a.best ? `• Melhor mês: <b>${mesLabel(a.best.mes)}</b>. Pior: <b>${mesLabel(a.worst.mes)}</b>.` : "");
}

function render(){
  const a = aggregate(filtered());
  renderKpis(a); renderMonthly(a); renderDonut(a); renderCategories(a); renderInsights(a);
}
document.getElementById("f-periodo").addEventListener("change", render);
catSelect.addEventListener("change", render);
render();
</script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entrada", default=str(ROOT / "exemplos" / "transacoes_limpos.csv"))
    parser.add_argument("--saida", default=str(Path(__file__).parent / "dashboard.html"))
    args = parser.parse_args()

    df = pd.read_csv(args.entrada, sep=";")
    records = df[["data", "descricao", "valor", "tipo", "categoria"]].to_dict("records")
    html = TEMPLATE.replace("__DATA__", json.dumps(records, ensure_ascii=False))
    out = Path(args.saida)
    out.write_text(html, encoding="utf-8")
    print(f"Dashboard gerado: {out} ({len(records)} transações embutidas)")


if __name__ == "__main__":
    main()
