const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const TIPO = { auto: "Automático", ia: "IA", manual: "Manual" };
let itens = [], categorias = {};
const abertos = new Set();

function toast(msg) { const t = $("toast"); t.textContent = msg; t.hidden = false; clearTimeout(t._h); t._h = setTimeout(() => (t.hidden = true), 2400); }

async function api(opts = {}) {
  const r = await fetch("/api/crm/checklist", { ...opts, headers: { "Content-Type": "application/json" }, credentials: "same-origin" });
  if (r.status === 401) { location.href = "/crm/"; throw new Error("Faça login."); }
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(d.erro || "Erro ao salvar.");
  return d;
}

function render() {
  const q = $("busca").value.trim().toLowerCase(), tp = $("fTipo").value, at = $("fAtivo").value;
  const ativos = itens.filter((i) => i.ativo);
  const n = (t) => ativos.filter((i) => i.tipo === t).length;
  $("resumo").textContent = `${ativos.length} de ${itens.length} itens ativos: ${n("auto")} automáticos, ${n("ia")} avaliados pela IA e ${n("manual")} manuais. As mudanças valem em até 1 minuto.`;
  const lista = itens.filter((i) => (!tp || i.tipo === tp) && (!at || i.ativo === (at === "1")) && (!q || `${i.titulo} ${i.problema} ${i.dica}`.toLowerCase().includes(q)));
  $("lista").innerHTML = Object.entries(categorias).map(([id, c]) => {
    const doGrupo = lista.filter((i) => i.cat === id);
    if (!doGrupo.length) return "";
    return `<h2>${esc(c.nome)}<span>${doGrupo.length} itens · peso ${c.peso} na nota</span></h2>` + doGrupo.map(itemHtml).join("");
  }).join("") || `<p class="muted">Nenhum item com esse filtro.</p>`;
}

function itemHtml(i) {
  const rotuloCriterio = i.tipo === "ia" ? "Pergunta que a IA responde" : "Como o lojista confere";
  return `<details data-id="${esc(i.id)}" class="${i.ativo ? "" : "off"}" ${abertos.has(i.id) ? "open" : ""}>
    <summary><input type="checkbox" class="ativo" ${i.ativo ? "checked" : ""} aria-label="Ativar ${esc(i.titulo)}"><span class="t">${esc(i.titulo)}</span>
      ${i.editado ? `<span class="pill ed">editado</span>` : ""}<span class="pill ${esc(i.tipo)}">${TIPO[i.tipo] || esc(i.tipo)}</span><span class="pill">peso ${Number(i.peso)}</span></summary>
    <form class="form">
      <label><span>Título</span><input name="titulo" maxlength="120" value="${esc(i.titulo)}"></label>
      <label><span>Problema (por que custa vendas)</span><textarea name="problema" maxlength="300">${esc(i.problema)}</textarea></label>
      <label><span>O que fazer</span><textarea name="dica" maxlength="300">${esc(i.dica)}</textarea></label>
      ${i.tipo === "auto" ? "" : `<label><span>${rotuloCriterio}</span><textarea name="criterio" maxlength="400">${esc(i.criterio)}</textarea></label>`}
      <div class="linha"><span class="muted">Peso</span><select name="peso" aria-label="Peso">${[1, 2, 3, 4, 5].map((p) => `<option ${p === Number(i.peso) ? "selected" : ""}>${p}</option>`).join("")}</select>
        <button class="btn" type="submit">Salvar</button>${i.editado ? `<button class="btn ghost restaurar" type="button">Restaurar padrão</button>` : ""}</div>
    </form></details>`;
}

function trocar(item) { const k = itens.findIndex((x) => x.id === item.id); if (k >= 0) itens[k] = item; render(); }
const idDe = (el) => el.closest("details").dataset.id;

$("lista").addEventListener("toggle", (e) => { const d = e.target; if (d.dataset?.id) d.open ? abertos.add(d.dataset.id) : abertos.delete(d.dataset.id); }, true);
$("lista").addEventListener("click", async (e) => {
  if (e.target.classList.contains("ativo")) e.stopPropagation();
  if (!e.target.classList.contains("restaurar")) return;
  try { trocar((await api({ method: "POST", body: JSON.stringify({ id: idDe(e.target) }) })).item); toast("Texto padrão restaurado"); } catch (err) { toast(err.message); }
});
$("lista").addEventListener("change", async (e) => {
  if (!e.target.classList.contains("ativo")) return;
  const ativo = e.target.checked;
  try { trocar((await api({ method: "PATCH", body: JSON.stringify({ id: idDe(e.target), ativo }) })).item); toast(ativo ? "Item ativado" : "Item desativado"); } catch (err) { toast(err.message); render(); }
});
$("lista").addEventListener("submit", async (e) => {
  e.preventDefault();
  const f = new FormData(e.target), corpo = { id: idDe(e.target), peso: Number(f.get("peso")) };
  for (const c of ["titulo", "problema", "dica", "criterio"]) if (f.has(c)) corpo[c] = f.get(c);
  try { trocar((await api({ method: "PATCH", body: JSON.stringify(corpo) })).item); toast("Item salvo"); } catch (err) { toast(err.message); }
});
for (const id of ["busca", "fTipo", "fAtivo"]) $(id).addEventListener("input", render);

api().then((d) => { itens = d.itens; categorias = d.categorias; render(); }).catch((e) => ($("resumo").textContent = e.message));
