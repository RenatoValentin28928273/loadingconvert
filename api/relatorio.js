// POST /api/relatorio  { lead: {nome, email, whatsapp, faturamento, consentimento}, analise: <resposta de /api/analisar> }
// Registra o lead e gera o plano de ajustes com Claude. Só roda depois do cadastro.
import Anthropic from "@anthropic-ai/sdk";
import { sql, temBanco, garantirTabelas } from "../lib/db.js";
import { sanitizarAnalise } from "../lib/sanitizar.js";
import { permitir } from "../lib/limite.js";
import { ITENS } from "../lib/checklist.js";
import { carregarItens } from "../lib/checklistDb.js";
import { aplicarAvaliacoesIa } from "../lib/motor.js";
import { pontuar } from "../lib/checks.js";
import { autenticado } from "../lib/auth.js";

// Salva o lead no CRM (Neon). Devolve o id ou null.
async function salvarNoCrm(lead, analise) {
  if (!temBanco) return null;
  try {
    await garantirTabelas();
    const { checks, categorias, metricas, screenshot, top3, nota, url, analisadoEm, contexto } = analise;
    const resumo = { checks, categorias, metricas, screenshot, top3, nota, url, analisadoEm, contexto };
    const [row] = await sql`
      INSERT INTO leads (nome, email, whatsapp, faturamento, url, nota, top3, analise)
      VALUES (${String(lead.nome).trim()}, ${String(lead.email).trim()}, ${String(lead.whatsapp).trim()},
              ${lead.faturamento || null}, ${url}, ${Number.isFinite(nota) ? nota : null},
              ${(top3 || []).map((t) => t.label).join(" | ")}, ${JSON.stringify(resumo)}::jsonb)
      RETURNING id`;
    return row.id;
  } catch (e) {
    console.error("[crm] falha ao salvar lead:", e.message);
    return null;
  }
}

async function salvarIa(id, ia, atualizacao) {
  if (!temBanco || !id || !ia) return;
  try {
    if (atualizacao) {
      await sql`UPDATE leads SET ia = ${JSON.stringify(ia)}::jsonb,
        nota = ${atualizacao.nota},
        analise = analise || ${JSON.stringify({ checks: atualizacao.checks, categorias: atualizacao.categorias, nota: atualizacao.nota })}::jsonb,
        atualizado_em = now() WHERE id = ${id}`;
    } else {
      await sql`UPDATE leads SET ia = ${JSON.stringify(ia)}::jsonb, atualizado_em = now() WHERE id = ${id}`;
    }
  } catch (e) {
    console.error("[crm] falha ao salvar IA:", e.message);
  }
}

const SCHEMA = {
  type: "object",
  additionalProperties: false,
  required: ["resumo", "pontos_fortes", "prioridades", "titulo_sugerido", "proximo_passo", "exemplos", "avaliacoes_itens"],
  properties: {
    avaliacoes_itens: {
      type: "array",
      description: "Uma avaliação para CADA item da lista 'Itens para avaliar', na mesma ordem.",
      items: {
        type: "object",
        additionalProperties: false,
        required: ["id", "resultado", "evidencia"],
        properties: {
          id: { type: "string", enum: ITENS.filter((i) => i.tipo === "ia").map((i) => i.id) },
          resultado: { type: "string", enum: ["ok", "falha", "incerto"], description: "incerto quando o print e o texto não permitem afirmar." },
          evidencia: { type: "string", description: "Uma frase dizendo o que você viu na página que justifica o resultado." },
        },
      },
    },
    resumo: { type: "string", description: "2 a 3 frases sobre o estado da página e o maior gargalo." },
    pontos_fortes: { type: "array", items: { type: "string" }, description: "Até 3 coisas que a página já faz bem." },
    prioridades: {
      type: "array",
      description: "De 3 a 6 ajustes, do maior para o menor impacto.",
      items: {
        type: "object",
        additionalProperties: false,
        required: ["titulo", "problema", "como_corrigir", "impacto", "esforco"],
        properties: {
          titulo: { type: "string" },
          problema: { type: "string", description: "O que está errado nesta página específica, citando o que foi visto." },
          como_corrigir: { type: "string", description: "Ação concreta, em 1 a 3 frases." },
          impacto: { type: "string", enum: ["alto", "médio", "baixo"] },
          esforco: { type: "string", enum: ["baixo", "médio", "alto"] },
        },
      },
    },
    titulo_sugerido: { type: "string", description: "Sugestão de título (H1) orientado a benefício para o produto." },
    exemplos: {
      type: "object",
      additionalProperties: false,
      description: "Textos prontos para ESTE produto, usados nos exemplos visuais. Escreva no tom da loja.",
      required: ["meta_description", "frase_troca", "titulo_h1", "faq", "descricao"],
      properties: {
        meta_description: { type: "string", description: "Meta description de até 155 caracteres para este produto." },
        frase_troca: { type: "string", description: "Frase curta de troca/garantia, no tom da loja, sem inventar prazos que a loja não oferece (use 'Troca fácil' se não souber o prazo)." },
        titulo_h1: { type: "string", description: "Título principal da página: nome do produto + benefício, até 70 caracteres." },
        faq: {
          type: "array",
          description: "3 perguntas que clientes deste produto costumam fazer, com respostas curtas. Não invente fatos (prazo, material, garantia) que não estejam na página; quando não souber, oriente o cliente a consultar ou chamar no WhatsApp.",
          items: { type: "object", additionalProperties: false, required: ["pergunta", "resposta"], properties: { pergunta: { type: "string" }, resposta: { type: "string" } } },
        },
        descricao: {
          type: "array",
          description: "4 seções curtas para a descrição do produto (ex.: Para quem é, Detalhes, Como usar ou cuidar, O que vem), usando apenas informações da página.",
          items: { type: "object", additionalProperties: false, required: ["titulo", "texto"], properties: { titulo: { type: "string" }, texto: { type: "string" } } },
        },
      },
    },
    proximo_passo: { type: "string", description: "Uma frase convidando para a auditoria ao vivo de 30 minutos." },
  },
};

const SYSTEM = `Você é especialista em CRO (otimização de conversão) de e-commerce no Brasil, da agência loadingconvert.
Você recebe o print da página no celular, o texto extraído e o resultado de checagens automáticas.
Escreva um diagnóstico em português do Brasil, direto e específico para ESTA página: cite elementos reais (título, preço, botões, textos) em vez de conselhos genéricos.
Regras:
- Baseie-se apenas no que está no print, no texto e nas checagens. Se algo não pôde ser verificado, não afirme que está ausente.
- Não prometa resultados, porcentagens de aumento ou números que não estejam nos dados.
- Considere o contexto brasileiro: Pix, parcelamento, frete/CEP, prazo, confiança (CNPJ, Reclame Aqui), WhatsApp.
- Prioridades do maior para o menor impacto em vendas. Linguagem simples, sem jargão.`;

async function registrarLead(lead, analise) {
  const payload = {
    data: new Date().toISOString(),
    nome: lead.nome,
    email: lead.email,
    whatsapp: lead.whatsapp,
    faturamento: lead.faturamento || "",
    url: analise.url,
    nota: analise.nota,
    top3: (analise.top3 || []).map((t) => t.label).join(" | "),
  };
  if (!process.env.LEAD_WEBHOOK_URL) {
    if (!temBanco) console.log("[lead] sem banco e sem LEAD_WEBHOOK_URL; lead só neste log", { url: payload.url, nota: payload.nota });
    return;
  }
  try {
    await fetch(process.env.LEAD_WEBHOOK_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
      signal: AbortSignal.timeout(8000),
    });
  } catch (e) {
    console.error("[lead] falha ao enviar para o webhook:", e.message);
  }
}

function validarLead(l) {
  if (!l || typeof l !== "object") return "Preencha seus dados.";
  if (typeof l.nome !== "string" || l.nome.trim().length < 2 || l.nome.length > 120) return "Informe seu nome.";
  if (typeof l.email !== "string" || l.email.length > 160 || !/^[^\s@<>"']+@[^\s@<>"']+\.[^\s@<>"']+$/.test(l.email.trim())) return "Informe um e-mail válido.";
  const w = String(l.whatsapp || "");
  if (w.length > 30 || !/^[\d\s()+\-.]+$/.test(w) || w.replace(/\D/g, "").length < 10) return "Informe um WhatsApp com DDD.";
  if (l.faturamento && (typeof l.faturamento !== "string" || l.faturamento.length > 60)) return "Faturamento inválido.";
  if (!l.consentimento) return "É preciso aceitar o contato para receber o relatório.";
  return null;
}

export default async function handler(req, res) {
  if (req.method !== "POST") return res.status(405).json({ erro: "Use POST." });
  const { lead } = req.body || {};
  const erroLead = validarLead(lead);
  if (erroLead) return res.status(400).json({ erro: erroLead });
  let analise;
  try {
    analise = sanitizarAnalise(req.body?.analise);
  } catch (e) {
    return res.status(400).json({ erro: e.message });
  }
  // Equipe logada no CRM não tem limite; público: 10 cadastros por hora por IP
  if (!autenticado(req) && !(await permitir(req, "relatorio", 10, 60))) {
    return res.status(429).json({ erro: "Muitos envios seguidos. Tente de novo em uma hora ou fale com a gente no WhatsApp." });
  }

  const [leadId] = await Promise.all([salvarNoCrm(lead, analise), registrarLead(lead, analise)]);

  if (!process.env.ANTHROPIC_API_KEY) {
    return res.status(200).json({
      ia: null,
      aviso: "Recebemos seus dados. Nossa equipe vai revisar sua página e te chamar no WhatsApp para conversar sobre os ajustes. Enquanto isso, o checklist completo está abaixo.",
    });
  }

  const checksTxt = analise.checks
    .filter((k) => k.tipo === "auto")
    .map((k) => `- [${k.ok === true ? "OK" : k.ok === false ? "FALHOU" : "NÃO VERIFICADO"}] (${k.cat}) ${k.label}`)
    .join(String.fromCharCode(10));
  // Itens de IA vêm do banco no servidor (nunca do navegador)
  const idsIa = new Set(ITENS.filter((it) => it.tipo === "ia").map((it) => it.id));
  const itensIa = (await carregarItens()).filter((it) => it.tipo === "ia" && idsIa.has(it.id));
  const itensIaTxt = itensIa.map((it) => `- ${it.id}: ${it.criterio}`).join(String.fromCharCode(10));
  const ctx = analise.contexto || {};
  const pr = analise.produto;
  const texto = `URL: ${analise.url}
Produto: ${pr?.nome || "(não identificado)"}${pr?.preco ? ` · preço R$ ${pr.preco}` : ""}${pr?.loja ? ` · loja ${pr.loja}` : ""}${pr?.marca ? ` · marca ${pr.marca}` : ""}
Nota geral automática: ${analise.nota}/100
Métricas mobile: ${JSON.stringify(analise.metricas)}
Title: ${ctx.title || "(vazio)"}
H1: ${ctx.h1 || "(não encontrado)"}
Meta description: ${ctx.metaDescription || "(vazia)"}
HTML legível pela análise: ${ctx.htmlAcessivel ? "sim" : "não (página renderizada via JavaScript; confie mais no print)"}

Checagens automáticas:
${checksTxt}

Itens para avaliar (responda em avaliacoes_itens; o print mostra só a primeira tela do celular, use também o texto):
${itensIaTxt}

Texto extraído da página:
${(ctx.texto || "").slice(0, 12000)}`;

  const content = [];
  const shot = typeof analise.screenshot === "string" ? analise.screenshot.match(/^data:image\/(jpeg|png|webp);base64,(.+)$/) : null;
  if (shot) content.push({ type: "image", source: { type: "base64", media_type: `image/${shot[1]}`, data: shot[2] } });
  content.push({ type: "text", text: texto });

  try {
    const client = new Anthropic(); // usa ANTHROPIC_API_KEY do ambiente
    const response = await client.beta.messages.create({
      model: "claude-opus-5-5",
      max_tokens: 16000,
      betas: ["server-side-fallback-2026-07-01"],
      fallbacks: "default",
      output_config: { effort: "medium", format: { type: "json_schema", schema: SCHEMA } },
      system: SYSTEM,
      messages: [{ role: "user", content }],
    });

    if (response.stop_reason === "refusal" || response.stop_reason === "max_tokens") {
      console.error("[ia] resposta incompleta:", response.stop_reason);
      return res.status(200).json({ ia: null, aviso: "Não foi possível gerar o plano com IA desta vez. Seu diagnóstico completo está abaixo." });
    }
    const bloco = response.content.find((b) => b.type === "text");
    const ia = bloco ? JSON.parse(bloco.text) : null;
    let atualizacao = null;
    if (ia?.avaliacoes_itens?.length) {
      const checks = aplicarAvaliacoesIa(analise.checks, ia.avaliacoes_itens);
      const { geral, categorias, vazamentos } = pontuar(checks);
      atualizacao = { checks, categorias, nota: geral, top3: vazamentos.slice(0, 3).map(({ id, label, dica, cat, problema, evidencia }) => ({ id, label, dica, cat, problema, evidencia })) };
    }
    await salvarIa(leadId, ia, atualizacao);
    return res.status(200).json({ ia, atualizacao });
  } catch (error) {
    if (error instanceof Anthropic.RateLimitError) console.error("[ia] limite de requisições");
    else if (error instanceof Anthropic.AuthenticationError) console.error("[ia] ANTHROPIC_API_KEY inválida ou ausente");
    else if (error instanceof Anthropic.APIError) console.error(`[ia] erro ${error.status}:`, error.message);
    else console.error("[ia] erro:", error.message);
    return res.status(200).json({ ia: null, aviso: "Não foi possível gerar o plano com IA agora. Seu diagnóstico completo está abaixo e nossa equipe vai te chamar." });
  }
}
