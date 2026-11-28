// Limpa a análise enviada pelo navegador antes de salvar no CRM ou mandar para a IA.
// O navegador não é confiável: qualquer campo pode ter sido alterado.
import { validarUrl } from "./url.js";
import { CATEGORIAS } from "./checks.js";

const txt = (v, max) => (typeof v === "string" ? v.slice(0, max) : "");
const STATUS_OK = new Set([true, false, null]);
const SHOT_RE = /^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+/]+=*$/;

export function sanitizarAnalise(a) {
  if (!a || typeof a !== "object") throw new Error("Rode o diagnóstico primeiro.");
  const url = validarUrl(a.url); // só http/https, sem endereços internos
  const nota = Number.isInteger(a.nota) && a.nota >= 0 && a.nota <= 100 ? a.nota : null;

  const TIPOS = new Set(["auto", "ia", "manual"]);
  const checks = (Array.isArray(a.checks) ? a.checks : []).slice(0, 200).map((k) => ({
    id: txt(k?.id, 30),
    cat: CATEGORIAS[k?.cat] ? k.cat : "conteudo",
    peso: Number.isInteger(k?.peso) && k.peso >= 0 && k.peso <= 5 ? k.peso : 1,
    label: txt(k?.label, 120),
    ok: STATUS_OK.has(k?.ok) ? k.ok : null,
    dica: txt(k?.dica, 300),
    problema: txt(k?.problema, 300),
    evidencia: txt(k?.evidencia, 500),
    tipo: TIPOS.has(k?.tipo) ? k.tipo : "auto",
    criterio: txt(k?.criterio, 400),
  }));
  if (!checks.length) throw new Error("Rode o diagnóstico primeiro.");

  const categorias = {};
  for (const id of Object.keys(CATEGORIAS)) {
    const c = a.categorias?.[id];
    const n = Number.isInteger(c?.nota) && c.nota >= 0 && c.nota <= 100 ? c.nota : null;
    categorias[id] = { nome: CATEGORIAS[id].nome, nota: n, verificados: Number.isInteger(c?.verificados) ? c.verificados : 0, total: Number.isInteger(c?.total) ? c.total : 0 };
  }

  const top3 = (Array.isArray(a.top3) ? a.top3 : []).slice(0, 3).map((t) => ({
    id: txt(t?.id, 30),
    label: txt(t?.label, 120),
    dica: txt(t?.dica, 300),
    cat: CATEGORIAS[t?.cat] ? t.cat : "conteudo",
    problema: txt(t?.problema, 300),
    evidencia: txt(t?.evidencia, 400),
  }));

  const m = a.metricas || {};
  const metricas = {
    performance: Number.isInteger(m.performance) && m.performance >= 0 && m.performance <= 100 ? m.performance : null,
    lcp: txt(m.lcp, 20) || null,
    cls: txt(m.cls, 20) || null,
    tbt: txt(m.tbt, 20) || null,
    peso: txt(m.peso, 20) || null,
  };

  const shot = typeof a.screenshot === "string" && a.screenshot.length < 400_000 && SHOT_RE.test(a.screenshot) ? a.screenshot : null;

  const c = a.contexto || {};
  const contexto = {
    title: txt(c.title, 300),
    h1: txt(c.h1, 300),
    metaDescription: txt(c.metaDescription, 400),
    texto: txt(c.texto, 12000),
    htmlAcessivel: c.htmlAcessivel === true,
  };

  const p = a.produto && typeof a.produto === "object" ? a.produto : null;
  const produto = p
    ? {
        nome: txt(p.nome, 120) || null,
        preco: typeof p.preco === "number" && p.preco > 0 && p.preco < 1_000_000 ? p.preco : null,
        loja: txt(p.loja, 40) || null,
        marca: txt(p.marca, 40) || null,
      }
    : null;

  return { url, nota, checks, categorias, top3, metricas, screenshot: shot, contexto, produto, analisadoEm: txt(a.analisadoEm, 40) };
}
