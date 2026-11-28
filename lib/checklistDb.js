// Checklist no banco (Neon): tabela checklist_itens, semeada a partir de lib/checklist.js.
// Itens editados no CRM (editado = true) não são sobrescritos quando o padrão do código muda.
import { sql, temBanco } from "./db.js";
import { ITENS } from "./checklist.js";

let semeado = null;
let cache = { em: 0, itens: null };
const CACHE_MS = 60_000;

function garantirChecklist() {
  if (!semeado) {
    semeado = (async () => {
      await sql`CREATE TABLE IF NOT EXISTS checklist_itens (
        id TEXT PRIMARY KEY,
        cat TEXT NOT NULL,
        tipo TEXT NOT NULL,
        peso INTEGER NOT NULL,
        titulo TEXT NOT NULL,
        problema TEXT NOT NULL,
        dica TEXT NOT NULL,
        criterio TEXT NOT NULL DEFAULT '',
        ativo BOOLEAN NOT NULL DEFAULT true,
        ordem INTEGER NOT NULL DEFAULT 0,
        editado BOOLEAN NOT NULL DEFAULT false,
        atualizado_em TIMESTAMPTZ NOT NULL DEFAULT now()
      )`;
      const linhas = ITENS.map((i, ordem) => ({ ...i, ordem }));
      // Insere itens novos; atualiza os não editados com o texto padrão mais recente
      await sql`
        INSERT INTO checklist_itens (id, cat, tipo, peso, titulo, problema, dica, criterio, ordem)
        SELECT id, cat, tipo, peso, titulo, problema, dica, criterio, ordem
        FROM jsonb_to_recordset(${JSON.stringify(linhas)}::jsonb)
          AS x(id text, cat text, tipo text, peso int, titulo text, problema text, dica text, criterio text, ordem int)
        ON CONFLICT (id) DO UPDATE SET
          cat = EXCLUDED.cat, tipo = EXCLUDED.tipo, ordem = EXCLUDED.ordem,
          peso = CASE WHEN checklist_itens.editado THEN checklist_itens.peso ELSE EXCLUDED.peso END,
          titulo = CASE WHEN checklist_itens.editado THEN checklist_itens.titulo ELSE EXCLUDED.titulo END,
          problema = CASE WHEN checklist_itens.editado THEN checklist_itens.problema ELSE EXCLUDED.problema END,
          dica = CASE WHEN checklist_itens.editado THEN checklist_itens.dica ELSE EXCLUDED.dica END,
          criterio = CASE WHEN checklist_itens.editado THEN checklist_itens.criterio ELSE EXCLUDED.criterio END`;
      // Itens que saíram do código não têm mais regra: saem da tabela também
      await sql`DELETE FROM checklist_itens WHERE id NOT IN (SELECT jsonb_array_elements_text(${JSON.stringify(ITENS.map((i) => i.id))}::jsonb))`;
    })().catch((e) => {
      semeado = null;
      throw e;
    });
  }
  return semeado;
}

// Itens ativos para o diagnóstico (com cache curto). Sem banco, usa o padrão do código.
export async function carregarItens() {
  if (!temBanco) return ITENS;
  if (cache.itens && Date.now() - cache.em < CACHE_MS) return cache.itens;
  try {
    await garantirChecklist();
    const linhas = await sql`
      SELECT id, cat, tipo, peso, titulo, problema, dica, criterio FROM checklist_itens
      WHERE ativo ORDER BY ordem`;
    cache = { em: Date.now(), itens: linhas };
    return linhas;
  } catch (e) {
    console.error("[checklist] falha ao ler do banco, usando padrão:", e.message);
    return ITENS;
  }
}

export function limparCacheChecklist() {
  cache = { em: 0, itens: null };
}

export async function listarTodos() {
  await garantirChecklist();
  return sql`SELECT * FROM checklist_itens ORDER BY ordem`;
}

export { garantirChecklist };
