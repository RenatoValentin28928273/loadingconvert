# Publicar a ferramenta de diagnóstico (Vercel)

A LP (`/`) e a ferramenta (`/diagnostico/`) rodam juntas na Vercel. As funções `/api/analisar` e `/api/relatorio` só funcionam lá. No GitHub Pages a ferramenta abre, mas não analisa.

## 1. Importar o projeto
1. Entre em https://vercel.com com a conta do GitHub.
2. **Add New → Project**, escolha o repositório `loadingconvert` e clique em **Deploy**. Não precisa mudar nenhuma configuração.

## 2. Variáveis de ambiente (Project → Settings → Environment Variables)
| Nome | Para quê | Onde conseguir |
|---|---|---|
| `ANTHROPIC_API_KEY` | Plano de ajustes com IA (Claude Opus 5.5) | console.anthropic.com → API Keys |
| `PSI_API_KEY` | Velocidade e print do celular (Google PageSpeed) | console.cloud.google.com → APIs → ative "PageSpeed Insights API" → Credenciais → Criar chave de API (grátis, 25 mil/dia) |
| `LEAD_WEBHOOK_URL` | Para onde vão os leads | URL do Apps Script abaixo (ou Zapier/Make/n8n) |

Depois de salvar, faça **Redeploy** para as variáveis valerem.

## 3. Leads numa planilha do Google (opcional, recomendado)
1. Crie uma planilha e vá em **Extensões → Apps Script**.
2. Cole:
```js
function doPost(e) {
  const d = JSON.parse(e.postData.contents);
  const sh = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
  if (sh.getLastRow() === 0) sh.appendRow(["Data","Nome","E-mail","WhatsApp","Faturamento","URL","Nota","Top 3"]);
  sh.appendRow([d.data, d.nome, d.email, d.whatsapp, d.faturamento, d.url, d.nota, d.top3]);
  return ContentService.createTextOutput("ok");
}
```
3. **Implantar → Nova implantação → App da Web**, executar como "Eu", acesso "Qualquer pessoa". Copie a URL e use em `LEAD_WEBHOOK_URL`.

## 4. Antes de divulgar
- Troque o número de WhatsApp em `diagnostico/index.html` (`const WHATSAPP = ...`) e em `index.html` (`5500000000000`).
- Custo estimado da IA: cerca de US$ 0,05 a 0,10 por relatório (só roda depois do cadastro).
