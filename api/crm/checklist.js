// /api/crm/checklist
//   GET                                                      → todos os itens (ativos e inativos)
//   PATCH {id, titulo?, problema?, dica?, criterio?, peso?, ativo?} → edita um item
//   POST  {id}                                               → restaura o texto padrão do item
import { sql, temBanco } from "../../lib/db.js";
import { exigirLogin } from "../../lib/auth.js";
import { listarTodos, garantirChecklist, limparCacheChecklist } from "../../lib/checklistDb.js";
import { CATEGORIAS, ITENS_POR_ID } from "../../lib/checklist.js";

const texto = (v, max) => {
  if (typeof v !== "string") return undefined;
  const t = v.trim();
  return t.length <= max ? t : undefined;
};

export default async function handler(req, res) {
  res.setHeader("Cache-Control", "no-store");
  if (!exigirLogin(req, res)) return;
  if (!temBanco) return res.status(503).json({ erro: "Banco de dados não conectado ao projeto." });

  if (req.method === "GET") {
    const itens = await listarTodos();
    return res.status(200).json({ itens, categorias: CATEGORIAS });
  }

  await garantirChecklist();
  const id = typeof req.body?.id === "string" ? req.body.id : "";
  if (!ITENS_POR_ID[id]) return res.status(400).json({ erro: "Item inválido." });

  if (req.method === "PATCH") {
    const b = req.body;
    const campos = {};
    for (const [nome, max, minimo] of [["titulo", 120, 3], ["problema", 300, 3], ["dica", 300, 3], ["criterio", 400, 0]]) {
      if (b[nome] === undefined) continue;
      const t = texto(b[nome], max);
      if (t === undefined || t.length < minimo) return res.status(400).json({ erro: `Campo "${nome}": use de ${minimo} a ${max} caracteres.` });
      campos[nome] = t;
    }
    // Sem critério, a IA não sabe o que avaliar e o item manual não explica como conferir
    if (campos.criterio === "" && ITENS_POR_ID[id].tipo !== "auto") return res.status(400).json({ erro: "O critério é obrigatório neste tipo de item." });
    if (b.peso !== undefined && (!Number.isInteger(b.peso) || b.peso < 1 || b.peso > 5)) return res.status(400).json({ erro: "O peso vai de 1 a 5." });
    if (b.ativo !== undefined && typeof b.ativo !== "boolean") return res.status(400).json({ erro: "Valor inválido para ativo." });

    const mudouTexto = Object.keys(campos).length > 0 || b.peso !== undefined;
    const [item] = await sql`
      UPDATE checklist_itens SET
        titulo = COALESCE(${campos.titulo ?? null}, titulo),
        problema = COALESCE(${campos.problema ?? null}, problema),
        dica = COALESCE(${campos.dica ?? null}, dica),
        criterio = COALESCE(${campos.criterio ?? null}, criterio),
        peso = COALESCE(${b.peso ?? null}::int, peso),
        ativo = COALESCE(${b.ativo ?? null}::boolean, ativo),
        editado = editado OR ${mudouTexto}::boolean,
        atualizado_em = now()
      WHERE id = ${id} RETURNING *`;
    limparCacheChecklist();
    return res.status(200).json({ item });
  }

  if (req.method === "POST") {
    const p = ITENS_POR_ID[id];
    const [item] = await sql`
      UPDATE checklist_itens SET titulo = ${p.titulo}, problema = ${p.problema}, dica = ${p.dica},
        criterio = ${p.criterio}, peso = ${p.peso}::int, ativo = true, editado = false, atualizado_em = now()
      WHERE id = ${id} RETURNING *`;
    limparCacheChecklist();
    return res.status(200).json({ item });
  }

  return res.status(405).json({ erro: "Método não permitido." });
}
