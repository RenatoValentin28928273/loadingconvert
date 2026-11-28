// Motor do diagnóstico: cruza os itens do checklist (banco) com os resultados das regras automáticas.
// Itens de IA ficam pendentes até o relatório completo; itens manuais viram tarefas para o lojista.

export function montarChecks(itens, resultados, { iaDisponivel }) {
  const checks = [];
  for (const item of itens) {
    const base = {
      id: item.id, cat: item.cat, tipo: item.tipo, peso: item.peso,
      label: item.titulo, problema: item.problema, dica: item.dica,
    };
    if (item.tipo === "auto") {
      const r = resultados[item.id];
      if (!r) continue; // item automático sem regra implementada: não entra
      checks.push({ ...base, ok: r.ok, evidencia: r.evidencia });
    } else if (item.tipo === "ia") {
      checks.push({
        ...base, ok: null, criterio: item.criterio,
        evidencia: iaDisponivel
          ? "Este ponto é avaliado pela IA, com o print e o texto da página, no relatório completo."
          : `Avaliação visual: confira olhando a sua página. ${item.criterio}`,
      });
    } else {
      checks.push({ ...base, ok: null, criterio: item.criterio, evidencia: `Confira você mesmo: ${item.criterio}` });
    }
  }
  return checks;
}

// Aplica as avaliações da IA (relatório completo) nos itens de IA pendentes
export function aplicarAvaliacoesIa(checks, avaliacoes) {
  const porId = new Map((avaliacoes || []).map((a) => [a.id, a]));
  return checks.map((k) => {
    if (k.tipo !== "ia") return k;
    const a = porId.get(k.id);
    if (!a) return k;
    const ok = a.resultado === "ok" ? true : a.resultado === "falha" ? false : null;
    return { ...k, ok, evidencia: `Avaliação da IA: ${String(a.evidencia || "").slice(0, 400)}` };
  });
}
