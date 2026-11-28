// Banco Postgres (Neon) do CRM. Cria as tabelas na primeira chamada.
import { neon } from "@neondatabase/serverless";

const url = process.env.DATABASE_URL || process.env.STORAGE_URL || process.env.POSTGRES_URL;
export const temBanco = !!url;
export const sql = url ? neon(url) : null;

export const STATUS = ["novo", "contatado", "auditoria", "proposta", "cliente", "perdido"];

let pronto = null;
export function garantirTabelas() {
  if (!sql) throw new Error("Banco de dados não configurado (DATABASE_URL).");
  if (!pronto) {
    pronto = (async () => {
      await sql`CREATE TABLE IF NOT EXISTS leads (
        id SERIAL PRIMARY KEY,
        criado_em TIMESTAMPTZ NOT NULL DEFAULT now(),
        atualizado_em TIMESTAMPTZ NOT NULL DEFAULT now(),
        nome TEXT NOT NULL,
        email TEXT NOT NULL,
        whatsapp TEXT NOT NULL,
        faturamento TEXT,
        url TEXT,
        nota INTEGER,
        top3 TEXT,
        status TEXT NOT NULL DEFAULT 'novo',
        valor NUMERIC(12,2),
        analise JSONB,
        ia JSONB
      )`;
      await sql`CREATE TABLE IF NOT EXISTS notas (
        id SERIAL PRIMARY KEY,
        lead_id INTEGER NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
        criado_em TIMESTAMPTZ NOT NULL DEFAULT now(),
        texto TEXT NOT NULL
      )`;
      await sql`CREATE INDEX IF NOT EXISTS leads_status_idx ON leads(status)`;
      await sql`CREATE INDEX IF NOT EXISTS notas_lead_idx ON notas(lead_id)`;
    })().catch((e) => {
      pronto = null;
      throw e;
    });
  }
  return pronto;
}
