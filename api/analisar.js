// POST /api/analisar  { url }
// Diagnóstico gratuito: PageSpeed (mobile) + checagens de CRO no HTML.
import { validarUrl } from "../lib/url.js";
import { extrairPagina, rodarChecks, pontuar } from "../lib/checks.js";
import { permitir } from "../lib/limite.js";
import { autenticado } from "../lib/auth.js";
import { extrairProduto } from "../lib/produto.js";
import { regrasExtras } from "../lib/regras.js";
import { carregarItens } from "../lib/checklistDb.js";
import { montarChecks } from "../lib/motor.js";

const UA =
  "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1";

async function buscarHtml(url) {
  try {
    // Segue redirecionamentos manualmente, validando cada destino (evita acesso a endereços internos)
    let atual = url;
    let r;
    for (let i = 0; i < 6; i++) {
      r = await fetch(atual, {
        headers: { "User-Agent": UA, "Accept-Language": "pt-BR,pt;q=0.9" },
        redirect: "manual",
        signal: AbortSignal.timeout(12000),
      });
      const destino = r.status >= 300 && r.status < 400 ? r.headers.get("location") : null;
      if (!destino) break;
      atual = validarUrl(new URL(destino, atual).toString());
      if (i === 5) return { html: "", status: 0 };
    }
    Object.defineProperty(r, "url", { value: atual });
    const tipo = r.headers.get("content-type") || "";
    if (!r.ok || !tipo.includes("html")) return { html: "", status: r.status };
    const html = (await r.text()).slice(0, 3_000_000);
    return { html, status: r.status, finalUrl: r.url };
  } catch {
    return { html: "", status: 0 };
  }
}

async function buscarPageSpeed(url) {
  const p = new URLSearchParams({ url, strategy: "mobile", locale: "pt_BR" });
  for (const cat of ["performance", "accessibility", "best-practices", "seo"]) p.append("category", cat);
  if (process.env.PSI_API_KEY) p.set("key", process.env.PSI_API_KEY);
  try {
    const r = await fetch(`https://www.googleapis.com/pagespeedonline/v5/runPagespeed?${p}`, {
      signal: AbortSignal.timeout(50000),
    });
    if (!r.ok) return null;
    return await r.json();
  } catch {
    return null;
  }
}

export default async function handler(req, res) {
  if (req.method !== "POST") return res.status(405).json({ erro: "Use POST." });

  let url;
  try {
    url = validarUrl(req.body?.url);
  } catch (e) {
    return res.status(400).json({ erro: e.message });
  }
  // Equipe logada no CRM não tem limite; público: 40 análises por hora por IP
  if (!autenticado(req) && !(await permitir(req, "analisar", 40, 60))) {
    return res.status(429).json({ erro: "Você fez muitas análises seguidas. Tente de novo em uma hora." });
  }

  const [{ html, status, finalUrl }, psi] = await Promise.all([buscarHtml(url), buscarPageSpeed(url)]);
  if (!html && !psi) {
    if (status === 404) return res.status(422).json({ erro: "Essa página não existe (erro 404). Confira o link do produto." });
    return res.status(422).json({
      erro: "Não conseguimos acessar essa página. Confira se o endereço está certo e se a loja está no ar.",
    });
  }

  const pagina = extrairPagina(html);
  const urlFinal = finalUrl || url;
  const iaDisponivel = !!process.env.ANTHROPIC_API_KEY;

  // Regras automáticas (originais + novas) → resultado por id
  const resultados = Object.fromEntries(rodarChecks(pagina, psi, urlFinal).map((k) => [k.id, { ok: k.ok, evidencia: k.evidencia }]));
  const produto = extrairProduto(html, pagina.texto, urlFinal);
  Object.assign(resultados, regrasExtras({ pagina, html, psi, url: urlFinal, produto }));

  // Itens ativos do checklist (banco) cruzados com os resultados
  const itens = await carregarItens();
  const checks = montarChecks(itens, resultados, { iaDisponivel });
  const { geral, categorias, vazamentos } = pontuar(checks);
  const lh = psi?.lighthouseResult;
  const num = (id) => {
    const v = lh?.audits?.[id]?.numericValue;
    return typeof v === "number" && Number.isFinite(v) ? v : null;
  };
  const virgula = (n, casas) => n.toFixed(casas).replace(".", ",");
  const lcpMs = num("largest-contentful-paint");
  const clsVal = num("cumulative-layout-shift");
  const tbtMs = num("total-blocking-time");
  const bytes = num("total-byte-weight");

  // Prints de evidência: print da página inteira + posição dos elementos apontados pelo Google
  const fps = lh?.fullPageScreenshot;
  // Lista todos os elementos (nodes) citados numa auditoria, na ordem em que aparecem
  const nodesDe = (detalhes) => {
    const out = [];
    const fila = [detalhes];
    while (fila.length) {
      const x = fila.shift();
      if (!x || typeof x !== "object") continue;
      if (typeof x.lhId === "string") out.push(x);
      for (const v of Object.values(x)) if (v && typeof v === "object") fila.push(v);
    }
    return out;
  };
  // Primeiro elemento visível (com tamanho) apontado pelas auditorias, na ordem de preferência
  const regiao = (...auditIds) => {
    for (const id of auditIds) {
      for (const n of nodesDe(lh?.audits?.[id]?.details)) {
        const r = fps?.nodes?.[n.lhId];
        if (r && r.width > 0 && r.height > 0 && r.left < (fps.screenshot?.width || 9999)) {
          return { left: r.left, top: r.top, width: r.width, height: r.height, rotulo: String(n.nodeLabel || "").slice(0, 80) };
        }
      }
    }
    return null;
  };
  const rects = fps?.screenshot?.data
    ? {
        lcp: regiao("lcp-breakdown-insight", "lcp-discovery-insight", "largest-contentful-paint-element"),
        cls: regiao("cls-culprits-insight", "layout-shifts", "layout-shift-elements"),
        alt: regiao("image-alt"),
        contraste: regiao("color-contrast"),
      }
    : {};
  const temRect = Object.values(rects).some(Boolean);
  const prints = temRect
    ? { full: { data: fps.screenshot.data, width: fps.screenshot.width, height: fps.screenshot.height }, rects }
    : null;

  res.setHeader("Cache-Control", "no-store");
  return res.status(200).json({
    url: finalUrl || url,
    analisadoEm: new Date().toISOString(),
    iaDisponivel,
    nota: geral,
    categorias,
    top3: vazamentos.slice(0, 3).map(({ id, label, dica, cat, problema, evidencia }) => ({ id, label, dica, cat, problema, evidencia })),
    checks,
    metricas: {
      performance: lh?.categories?.performance?.score != null ? Math.round(lh.categories.performance.score * 100) : null,
      lcp: lcpMs == null ? null : `${virgula(lcpMs / 1000, 1)} s`,
      cls: clsVal == null ? null : clsVal < 0.0005 ? "0" : virgula(clsVal, clsVal < 0.01 ? 3 : 2),
      tbt: tbtMs == null ? null : `${Math.round(tbtMs).toLocaleString("pt-BR")} ms`,
      peso: bytes == null ? null : bytes >= 1_000_000 ? `${virgula(bytes / 1_048_576, 1)} MB` : `${Math.round(bytes / 1024)} KB`,
    },
    // Valores brutos para a explicação de cada métrica na tela
    metricasNum: { lcpMs, cls: clsVal, tbtMs, bytes },
    screenshot: lh?.audits?.["final-screenshot"]?.details?.data || null,
    prints,
    produto,
    // Material para o relatório com IA (enviado de volta em /api/relatorio)
    contexto: {
      title: pagina.title,
      h1: pagina.h1s[0] || "",
      h1s: pagina.h1s.slice(0, 5).map((x) => x.slice(0, 120)),
      metaDescription: pagina.metaDescription,
      texto: pagina.texto.slice(0, 12000),
      htmlAcessivel: pagina.palavras >= 80,
      statusHttp: status,
    },
    avisos: [
      ...(pagina.palavras < 80
        ? ["O conteúdo desta página é carregado por JavaScript ou bloqueou nossa leitura. Algumas checagens ficaram como “não verificado”."]
        : []),
      ...(!psi ? ["O Google PageSpeed não respondeu. As notas de velocidade ficaram de fora."] : []),
    ],
  });
}
