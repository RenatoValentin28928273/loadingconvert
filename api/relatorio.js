// POST /api/relatorio  { lead: {nome, email, whatsapp, faturamento, consentimento}, analise: <resposta de /api/analisar> }
// Registra o lead e gera o plano de ajustes com Claude. Só roda depois do cadastro.
import Anthropic from "@anthropic-ai/sdk";

const SCHEMA = {
  type: "object",
  additionalProperties: false,
  required: ["resumo", "pontos_fortes", "prioridades", "titulo_sugerido", "proximo_passo"],
  properties: {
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
    console.log("[lead] LEAD_WEBHOOK_URL não configurado; lead não enviado", { url: payload.url, nota: payload.nota });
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
  if (!l.nome || String(l.nome).trim().length < 2) return "Informe seu nome.";
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(String(l.email || ""))) return "Informe um e-mail válido.";
  if (String(l.whatsapp || "").replace(/\D/g, "").length < 10) return "Informe um WhatsApp com DDD.";
  if (!l.consentimento) return "É preciso aceitar o contato para receber o relatório.";
  return null;
}

export default async function handler(req, res) {
  if (req.method !== "POST") return res.status(405).json({ erro: "Use POST." });
  const { lead, analise } = req.body || {};
  const erroLead = validarLead(lead);
  if (erroLead) return res.status(400).json({ erro: erroLead });
  if (!analise?.url || !Array.isArray(analise.checks)) return res.status(400).json({ erro: "Rode o diagnóstico primeiro." });

  await registrarLead(lead, analise);

  if (!process.env.ANTHROPIC_API_KEY) {
    return res.status(200).json({
      ia: null,
      aviso: "Recebemos seus dados. Nossa equipe vai revisar sua página e te chamar no WhatsApp para conversar sobre os ajustes. Enquanto isso, o checklist completo está abaixo.",
    });
  }

  const checksTxt = analise.checks
    .map((k) => `- [${k.ok === true ? "OK" : k.ok === false ? "FALHOU" : "NÃO VERIFICADO"}] (${k.cat}) ${k.label}`)
    .join("\n");
  const ctx = analise.contexto || {};
  const texto = `URL: ${analise.url}
Nota geral automática: ${analise.nota}/100
Métricas mobile: ${JSON.stringify(analise.metricas)}
Title: ${ctx.title || "(vazio)"}
H1: ${ctx.h1 || "(não encontrado)"}
Meta description: ${ctx.metaDescription || "(vazia)"}
HTML legível pela análise: ${ctx.htmlAcessivel ? "sim" : "não (página renderizada via JavaScript; confie mais no print)"}

Checagens automáticas:
${checksTxt}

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
    return res.status(200).json({ ia });
  } catch (error) {
    if (error instanceof Anthropic.RateLimitError) console.error("[ia] limite de requisições");
    else if (error instanceof Anthropic.AuthenticationError) console.error("[ia] ANTHROPIC_API_KEY inválida ou ausente");
    else if (error instanceof Anthropic.APIError) console.error(`[ia] erro ${error.status}:`, error.message);
    else console.error("[ia] erro:", error.message);
    return res.status(200).json({ ia: null, aviso: "Não foi possível gerar o plano com IA agora. Seu diagnóstico completo está abaixo e nossa equipe vai te chamar." });
  }
}
