// /api/crm/lead
//   GET    ?id=1                         → ficha completa (análise, IA, anotações)
//   PATCH  {id, status?, valor?}         → atualiza o lead
//   POST   {id, texto}                   → adiciona anotação
//   DELETE ?id=1                         → apaga o lead e as anotações
import { sql, garantirTabelas, temBanco, STATUS } from "../../lib/db.js";
import { exigirLogin } from "../../lib/auth.js";

const idValido = (v) => (Number.isInteger(Number(v)) && Number(v) > 0 ? Number(v) : null);

export default async function handler(req, res) {
  res.setHeader("Cache-Control", "no-store");
  if (!exigirLogin(req, res)) return;
  if (!temBanco) return res.status(503).json({ erro: "Banco de dados não conectado ao projeto." });
  await garantirTabelas();

  if (req.method === "GET") {
    const id = idValido(req.query?.id);
    if (!id) return res.status(400).json({ erro: "id inválido." });
    const [lead] = await sql`SELECT * FROM leads WHERE id = ${id}`;
    if (!lead) return res.status(404).json({ erro: "Lead não encontrado." });
    const notas = await sql`SELECT id, criado_em, texto FROM notas WHERE lead_id = ${id} ORDER BY criado_em DESC`;
    return res.status(200).json({ lead, notas });
  }

  if (req.method === "PATCH") {
    const id = idValido(req.body?.id);
    if (!id) return res.status(400).json({ erro: "id inválido." });
    const { status, valor } = req.body;
    if (status !== undefined && !STATUS.includes(status)) return res.status(400).json({ erro: "Status inválido." });
    let v;
    if (valor !== undefined) {
      const s = String(valor ?? "").replace(/[R$\s]/g, "");
      // "4.997,50" (formato BR) ou "4997.50" / "4997"
      v = s === "" ? null : Number(s.includes(",") ? s.replace(/\./g, "").replace(",", ".") : s);
      if (v !== null && (!Number.isFinite(v) || v < 0)) return res.status(400).json({ erro: "Valor inválido." });
    }
    const [lead] = await sql`
      UPDATE leads SET
        status = COALESCE(${status ?? null}, status),
        valor = CASE WHEN ${valor !== undefined} THEN ${v ?? null}::numeric ELSE valor END,
        atualizado_em = now()
      WHERE id = ${id}
      RETURNING id, status, valor, atualizado_em`;
    if (!lead) return res.status(404).json({ erro: "Lead não encontrado." });
    const NOMES = { novo: "Novo", contatado: "Contatado", auditoria: "Auditoria marcada", proposta: "Proposta enviada", cliente: "Cliente", perdido: "Perdido" };
    if (status) await sql`INSERT INTO notas (lead_id, texto) VALUES (${id}, ${"Etapa alterada para: " + NOMES[status]})`;
    return res.status(200).json({ lead });
  }

  if (req.method === "POST") {
    const id = idValido(req.body?.id);
    const texto = String(req.body?.texto || "").trim().slice(0, 5000);
    if (!id || !texto) return res.status(400).json({ erro: "Escreva a anotação." });
    const [nota] = await sql`INSERT INTO notas (lead_id, texto) VALUES (${id}, ${texto}) RETURNING id, criado_em, texto`;
    await sql`UPDATE leads SET atualizado_em = now() WHERE id = ${id}`;
    return res.status(200).json({ nota });
  }

  if (req.method === "DELETE") {
    const id = idValido(req.query?.id);
    if (!id) return res.status(400).json({ erro: "id inválido." });
    await sql`DELETE FROM leads WHERE id = ${id}`;
    return res.status(200).json({ ok: true });
  }

  return res.status(405).json({ erro: "Método não permitido." });
}
