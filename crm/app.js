const COLUNAS = [
  { id: "novo", nome: "Novo", cor: "#C6F432" },
  { id: "contatado", nome: "Contatado", cor: "#7CC4FA" },
  { id: "auditoria", nome: "Auditoria marcada", cor: "#B49CFF" },
  { id: "proposta", nome: "Proposta enviada", cor: "#F5C451" },
  { id: "cliente", nome: "Cliente", cor: "#4ADE80" },
  { id: "perdido", nome: "Perdido", cor: "#FF6B5A" },
];
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
// Só aceita links http(s) e prints em data:image base64 (bloqueia javascript: e atributos injetados)
const linkSeguro = (u) => { try { const x = new URL(u); return x.protocol === "https:" || x.protocol === "http:" ? x.href : ""; } catch { return ""; } };
const printSeguro = (s) => (typeof s === "string" && /^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+/]+=*$/.test(s) ? s : "");
const brl = (v) => (v == null ? "–" : Number(v).toLocaleString("pt-BR", { style: "currency", currency: "BRL", maximumFractionDigits: 0 }));
const corNota = (n) => (n == null ? "#4A4A52" : n >= 75 ? "#C6F432" : n >= 50 ? "#F5C451" : "#FF6B5A");
const dominio = (u) => { try { return new URL(u).hostname.replace(/^www\./, ""); } catch { return u || ""; } };
const quando = (d) => {
  const s = (Date.now() - new Date(d)) / 1000;
  if (s < 3600) return `há ${Math.max(1, Math.round(s / 60))} min`;
  if (s < 86400) return `há ${Math.round(s / 3600)} h`;
  if (s < 86400 * 30) return `há ${Math.round(s / 86400)} d`;
  return new Date(d).toLocaleDateString("pt-BR");
};
const dataHora = (d) => new Date(d).toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" });
let leads = [];

function toast(msg) { const t = $("toast"); t.textContent = msg; t.style.display = "block"; clearTimeout(t._h); t._h = setTimeout(() => (t.style.display = "none"), 2200); }

async function api(url, opts = {}) {
  const r = await fetch(url, { ...opts, headers: { "Content-Type": "application/json" }, credentials: "same-origin" });
  const data = await r.json().catch(() => ({}));
  if (r.status === 401) { mostrarLogin(); throw new Error("Sessão expirada"); }
  if (!r.ok) throw new Error(data.erro || "Erro");
  return data;
}

function mostrarLogin() { $("app").style.display = "none"; $("login").style.display = "flex"; $("senha").focus(); }
function mostrarApp() { $("login").style.display = "none"; $("app").style.display = "flex"; carregar(); }

$("formLogin").addEventListener("submit", async (e) => {
  e.preventDefault(); $("erroLogin").textContent = "";
  try {
    const r = await fetch("/api/crm/login", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ senha: $("senha").value }) });
    const d = await r.json();
    if (!r.ok) throw new Error(d.erro);
    $("senha").value = ""; mostrarApp();
  } catch (err) { $("erroLogin").textContent = err.message; }
});
$("btnSair").addEventListener("click", async () => { await fetch("/api/crm/login", { method: "DELETE" }); mostrarLogin(); });
$("btnAtualizar").addEventListener("click", () => carregar());
$("busca").addEventListener("input", () => render());

async function carregar() {
  try { leads = (await api("/api/crm/leads")).leads; render(); }
  catch (err) { if (err.message !== "Sessão expirada") toast(err.message); }
}

function render() {
  const q = $("busca").value.trim().toLowerCase();
  const lista = q ? leads.filter((l) => [l.nome, l.email, l.url, l.whatsapp].join(" ").toLowerCase().includes(q)) : leads;

  const semana = leads.filter((l) => Date.now() - new Date(l.criado_em) < 7 * 86400000).length;
  const clientes = leads.filter((l) => l.status === "cliente");
  const fechados = clientes.length + leads.filter((l) => l.status === "perdido").length;
  const abertas = leads.filter((l) => l.status === "proposta").reduce((s, l) => s + Number(l.valor || 0), 0);
  const ganho = clientes.reduce((s, l) => s + Number(l.valor || 0), 0);
  $("kpis").innerHTML = [
    [semana, "Leads nos últimos 7 dias"],
    [leads.length, "Leads no total"],
    [fechados ? Math.round((clientes.length / fechados) * 100) + "%" : "–", "Taxa de fechamento"],
    [brl(abertas), "Em propostas abertas"],
    [brl(ganho), "Fechado com clientes"],
  ].map(([v, k]) => `<div class="kpi"><b>${v}</b><span>${k}</span></div>`).join("");

  $("board").innerHTML = COLUNAS.map((c) => {
    const itens = lista.filter((l) => l.status === c.id);
    const soma = itens.reduce((s, l) => s + Number(l.valor || 0), 0);
    return `<section class="col" data-status="${c.id}">
      <h3><span><span class="dot" style="background:${c.cor}"></span>${c.nome}</span><i>${itens.length}${soma ? " · " + brl(soma) : ""}</i></h3>
      <div class="cards">${itens.map(cardHtml).join("") || `<p class="vazio">Arraste um card para cá</p>`}</div></section>`;
  }).join("");

  document.querySelectorAll(".card").forEach((el) => {
    el.addEventListener("click", () => abrirFicha(el.dataset.id));
    el.addEventListener("dragstart", (e) => { e.dataTransfer.setData("text/plain", el.dataset.id); el.classList.add("drag"); });
    el.addEventListener("dragend", () => el.classList.remove("drag"));
  });
  document.querySelectorAll(".col").forEach((col) => {
    col.addEventListener("dragover", (e) => { e.preventDefault(); col.classList.add("over"); });
    col.addEventListener("dragleave", () => col.classList.remove("over"));
    col.addEventListener("drop", (e) => { e.preventDefault(); col.classList.remove("over"); mudarStatus(Number(e.dataTransfer.getData("text/plain")), col.dataset.status); });
  });
}

function cardHtml(l) {
  return `<article class="card" draggable="true" data-id="${l.id}">
    <div class="top"><div><div class="nome">${esc(l.nome)}</div><div class="loja">${esc(dominio(l.url))}</div></div>
    <span class="nota" style="background:${corNota(l.nota)}">${l.nota ?? "–"}</span></div>
    <div class="meta"><span class="pill">${quando(l.criado_em)}</span>${l.faturamento ? `<span class="pill">${esc(l.faturamento)}</span>` : ""}${l.valor ? `<span class="pill" style="color:var(--acc)">${brl(l.valor)}</span>` : ""}${l.qtd_notas ? `<span class="pill">✎ ${l.qtd_notas}</span>` : ""}</div>
  </article>`;
}

async function mudarStatus(id, status) {
  const l = leads.find((x) => x.id === id);
  if (!l || l.status === status) return;
  const antes = l.status; l.status = status; render();
  try { await api("/api/crm/lead", { method: "PATCH", body: JSON.stringify({ id, status }) }); l.qtd_notas++; render(); toast("Movido para " + COLUNAS.find((c) => c.id === status).nome); }
  catch (err) { l.status = antes; render(); toast(err.message); }
}

function linkWhats(l) {
  let n = String(l.whatsapp || "").replace(/\D/g, "");
  if (n.length <= 11) n = "55" + n;
  const top = (l.top3 || "").split(" | ")[0];
  const msg = `Oi, ${String(l.nome).split(" ")[0]}! Aqui é da loadingconvert. Vi o diagnóstico da ${dominio(l.url)}: nota ${l.nota ?? "-"}/100.` +
    (top ? ` O ponto que mais chamou atenção foi: ${top.toLowerCase()}.` : "") + ` Posso te mostrar em 30 minutos como resolver?`;
  return `https://wa.me/${n}?text=${encodeURIComponent(msg)}`;
}

async function abrirFicha(id) {
  $("ficha").style.display = "flex";
  $("painel").innerHTML = `<p class="muted">Carregando…</p>`;
  try {
    const { lead: l, notas } = await api(`/api/crm/lead?id=${id}`);
    const a = l.analise || {};
    const ia = l.ia;
    $("painel").innerHTML = `
      <div class="fh"><div><h2>${esc(l.nome)}</h2><p class="muted">${esc(dominio(l.url))} · entrou ${dataHora(l.criado_em)}</p></div><button class="x" id="fechar">×</button></div>
      <div class="linha" style="margin-top:16px;flex-wrap:wrap">
        <a class="btn" target="_blank" rel="noopener" href="${linkWhats(l)}">Chamar no WhatsApp</a>
        <a class="btn ghost" href="mailto:${esc(l.email)}">E-mail</a>
        ${linkSeguro(l.url) ? `<a class="btn ghost" target="_blank" rel="noopener noreferrer" href="${esc(linkSeguro(l.url))}">Abrir loja ↗</a>` : ""}
      </div>

      <div class="sec"><h4>Negócio</h4>
        <div class="grid2">
          <label><span class="muted" style="font-size:12px">Etapa</span><select id="fStatus">${COLUNAS.map((c) => `<option value="${c.id}" ${c.id === l.status ? "selected" : ""}>${c.nome}</option>`).join("")}</select></label>
          <label><span class="muted" style="font-size:12px">Valor da proposta (R$)</span><input id="fValor" inputmode="decimal" placeholder="4997" value="${l.valor != null ? Number(l.valor).toLocaleString("pt-BR") : ""}"></label>
        </div>
        <div class="grid2 dados" style="margin-top:14px">
          <div><span>E-mail</span>${esc(l.email)}</div><div><span>WhatsApp</span>${esc(l.whatsapp)}</div>
          <div><span>Faturamento</span>${esc(l.faturamento || "–")}</div><div><span>Página analisada</span><span style="color:var(--txt);word-break:break-all">${esc(l.url)}</span></div>
        </div>
      </div>

      <div class="sec"><h4>Anotações</h4>
        <textarea id="fNota" placeholder="Ex.: liguei, pediu proposta para 2 páginas. Retornar sexta."></textarea>
        <button class="btn" id="btnNota" style="margin-top:8px">Adicionar anotação</button>
        <div id="listaNotas">${notas.map(notaHtml).join("") || `<p class="muted" style="margin-top:8px">Nenhuma anotação ainda.</p>`}</div>
      </div>

      <div class="sec"><h4>Diagnóstico · nota ${l.nota ?? "–"}</h4>
        <div class="linha">
          ${printSeguro(a.screenshot) ? `<img class="shot" src="${printSeguro(a.screenshot)}" alt="Print no celular">` : ""}
          <div style="flex:1">${["velocidade", "primeira_dobra", "oferta", "compra", "confianca", "prova", "entrega", "conteudo", "midia", "mobile", "duvidas", "seo", "medicao"].map((k) => (a.categorias || {})[k]).filter((c) => c && c.nota !== null).map((c) => `
            <div class="barra"><span>${esc(c.nome)}</span><b style="color:${corNota(c.nota)}">${Number.isFinite(c.nota) ? c.nota : "n/v"}</b></div>
            <div class="bar"><i style="width:${Number(c.nota) || 0}%;background:${corNota(c.nota)}"></i></div>`).join("")}
          </div>
        </div>
        ${(a.top3 || []).length ? `<p style="margin-top:14px;font-weight:700">Maiores vazamentos</p>${a.top3.map((t, i) => `<p class="muted" style="font-size:14px;margin-top:4px">${i + 1}. ${esc(t.label)}</p>`).join("")}` : ""}
        ${a.checks ? `<details style="margin-top:12px"><summary class="muted" style="cursor:pointer">Ver os ${a.checks.length} pontos</summary>${a.checks.map((k) => `<p style="font-size:14px;margin-top:4px"><span style="color:${k.ok === true ? "var(--acc)" : k.ok === false ? "var(--red)" : "var(--mut)"}">${k.ok === true ? "✓" : k.ok === false ? "✕" : "?"}</span> ${esc(k.label)}</p>`).join("")}</details>` : ""}
      </div>

      ${ia ? `<div class="sec"><h4>Plano gerado pela IA</h4><p class="muted">${esc(ia.resumo)}</p>
        ${ia.prioridades.map((p, i) => `<div class="prio"><b>${i + 1}. ${esc(p.titulo)}</b> <span class="pill">impacto ${esc(p.impacto)}</span><p>${esc(p.problema)}</p><p><b style="color:var(--txt)">Como corrigir:</b> ${esc(p.como_corrigir)}</p></div>`).join("")}
        <p style="margin-top:12px"><span class="muted">Título sugerido:</span> “${esc(ia.titulo_sugerido)}”</p></div>` : ""}

      <div class="sec"><button class="btn danger" id="btnApagar">Apagar lead</button></div>`;

    $("fechar").onclick = fecharFicha;
    $("fStatus").onchange = async (e) => { await mudarStatus(l.id, e.target.value); abrirFicha(l.id); };
    $("fValor").onchange = async (e) => {
      try { const r = await api("/api/crm/lead", { method: "PATCH", body: JSON.stringify({ id: l.id, valor: e.target.value }) });
        const x = leads.find((y) => y.id === l.id); if (x) x.valor = r.lead.valor; render(); toast("Valor salvo"); }
      catch (err) { toast(err.message); }
    };
    $("btnNota").onclick = async () => {
      const texto = $("fNota").value.trim(); if (!texto) return;
      try { const { nota } = await api("/api/crm/lead", { method: "POST", body: JSON.stringify({ id: l.id, texto }) });
        $("fNota").value = ""; const lista = $("listaNotas"); if (!notas.length) lista.innerHTML = ""; notas.unshift(nota); lista.insertAdjacentHTML("afterbegin", notaHtml(nota));
        const x = leads.find((y) => y.id === l.id); if (x) { x.qtd_notas++; render(); } }
      catch (err) { toast(err.message); }
    };
    $("btnApagar").onclick = async () => {
      const ok = prompt(`Para apagar ${l.nome} e todas as anotações (não dá para desfazer), digite APAGAR:`);
      if (ok !== "APAGAR") return;
      try { await api(`/api/crm/lead?id=${l.id}`, { method: "DELETE" }); leads = leads.filter((x) => x.id !== l.id); fecharFicha(); render(); toast("Lead apagado"); }
      catch (err) { toast(err.message); }
    };
  } catch (err) { $("painel").innerHTML = `<p class="erro">${esc(err.message)}</p>`; }
}

const notaHtml = (n) => `<div class="nota-item"><small>${dataHora(n.criado_em)}</small>${esc(n.texto)}</div>`;
function fecharFicha() { $("ficha").style.display = "none"; }
$("ficha").addEventListener("click", (e) => { if (e.target.id === "ficha") fecharFicha(); });
document.addEventListener("keydown", (e) => { if (e.key === "Escape") fecharFicha(); });

fetch("/api/crm/login").then((r) => r.json()).then((d) => (d.logado ? mostrarApp() : mostrarLogin())).catch(mostrarLogin);
