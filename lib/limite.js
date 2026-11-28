// Limite de requisições por IP, guardado no Postgres (funciona entre instâncias da Vercel).
// O IP é guardado só como hash.
import { createHash } from "node:crypto";
import { sql, temBanco } from "./db.js";

let pronto = null;
function garantirTabela() {
  if (!pronto) {
    pronto = (async () => {
      await sql`CREATE TABLE IF NOT EXISTS limites (
        chave TEXT NOT NULL,
        criado_em TIMESTAMPTZ NOT NULL DEFAULT now()
      )`;
      await sql`CREATE INDEX IF NOT EXISTS limites_chave_idx ON limites(chave, criado_em)`;
    })().catch((e) => {
      pronto = null;
      throw e;
    });
  }
  return pronto;
}

export function ipDe(req) {
  const h = req.headers || {};
  return String(h["x-real-ip"] || String(h["x-forwarded-for"] || "").split(",")[0] || "desconhecido").trim();
}

// Retorna true se a ação está liberada. Ex.: await permitir(req, "login", 10, 15) → 10 por 15 min.
export async function permitir(req, acao, maximo, minutos) {
  if (!temBanco) return true; // sem banco, não há como contar
  try {
    await garantirTabela();
    const chave = acao + ":" + createHash("sha256").update("lc:" + ipDe(req)).digest("hex").slice(0, 32);
    const [{ n }] = await sql`
      SELECT count(*)::int AS n FROM limites
      WHERE chave = ${chave} AND criado_em > now() - make_interval(mins => ${minutos})`;
    if (n >= maximo) return false;
    await sql`INSERT INTO limites (chave) VALUES (${chave})`;
    // limpeza ocasional
    if (Math.random() < 0.02) await sql`DELETE FROM limites WHERE criado_em < now() - interval '2 days'`;
    return true;
  } catch (e) {
    console.error("[limite] falha:", e.message);
    return true; // não derruba o site se o contador falhar
  }
}
