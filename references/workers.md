# Módulo Cloudflare Workers: padrões de construção e deploy

Carregue este módulo somente depois que a decisão de plataforma cair em Workers (puro ou híbrido). Pré-requisito: `references/setup-cloudflare.md` concluído (wrangler logado).

## Antes de tudo: qual conta?

Se o aluno tem mais de uma conta Cloudflare (dele, do cliente, da empresa), **pergunte em qual conta o Worker vai morar antes de criar qualquer coisa**. `npx wrangler whoami` mostra a conta ativa. Worker de cliente na conta errada é retrabalho garantido.

## Estrutura mínima de um Worker de automação

```
meu-worker/
├── wrangler.jsonc      ← nome, bindings, cron
└── src/
    └── index.js        ← handlers
```

`wrangler.jsonc` típico:

```jsonc
{
  "name": "webhook-vendas",
  "main": "src/index.js",
  "compatibility_date": "2026-08-01",
  // O cron entra SOMENTE no segundo deploy, depois do teste aprovado (ver
  // "Deploy em dois tempos" abaixo). Cron é UTC: 11h UTC = 8h Brasília.
  // "triggers": { "crons": ["0 11 * * *"] },
  "d1_databases": [
    { "binding": "DB", "database_name": "eventos", "database_id": "PREENCHER_APOS_CRIAR" }
  ]
}
```

Os dois handlers que cobrem automação:

```js
export default {
  // Recebe HTTP (webhooks)
  async fetch(request, env, ctx) {
    if (request.method !== "POST") return new Response("ok", { status: 200 });
    const payload = await request.json();
    // 1. validar origem  2. gravar no D1  3. responder 200 rápido
    ctx.waitUntil(processar(payload, env));   // processamento sai do caminho da resposta
    return new Response("received", { status: 200 });
  },
  // Roda no horário (relatórios, conferências)
  async scheduled(event, env, ctx) {
    // Trava de ativação manual: o Worker sobe com a automação DESLIGADA.
    // O aluno liga quando revisar: npx wrangler secret put AUTOMACAO_ATIVA  (valor: 1)
    if (env.AUTOMACAO_ATIVA !== "1") return;
    ctx.waitUntil(rotinaDiaria(env));
  },
};
```

## Regras da casa

1. **Webhook responde 200 em milissegundos e processa via `ctx.waitUntil`.** A plataforma que chamou não espera seu processamento: espera confirmação de recebimento.
2. **Valide a origem do webhook** (assinatura, token no header ou segredo na URL). Endpoint público sem validação é convite.
3. **Dado que importa vai pro D1, append-only:** cada evento vira uma linha nova (`INSERT`), nunca `UPDATE` destrutivo. Histórico é o que salva quando algo der errado. KV é só pra contador ou flag simples.
4. **Segredo nunca no código:** `npx wrangler secret put NOME_DO_SEGREDO` e leia de `env.NOME_DO_SEGREDO`. Código de Worker vai pra repositório; segredo em repositório é vazamento.
5. **Cron é UTC.** Sempre converta e comente a conversão no wrangler.jsonc, como no exemplo acima.

## Criando o D1

```bash
npx wrangler d1 create eventos
# copie o database_id que ele imprime pro wrangler.jsonc
npx wrangler d1 execute eventos --remote --command "CREATE TABLE IF NOT EXISTS eventos (id INTEGER PRIMARY KEY AUTOINCREMENT, tipo TEXT, evento_id TEXT UNIQUE, payload TEXT, criado_em TEXT DEFAULT (datetime('now')));"
```

O `UNIQUE` em `evento_id` é a idempotência de graça: reenvio do mesmo evento falha no INSERT e você ignora.

## Deploy em dois tempos (a regra "nasce desativado" nos Workers)

Diferente do n8n, `wrangler deploy` publica o Worker vivo na hora. Por isso a regra 2 do método (nada nasce ligado) aqui vira procedimento:

1. Mostre o código completo ao aluno antes do deploy (gate da Fase 5).
2. **Primeiro deploy SEM gatilho automático:** o bloco `triggers` fica comentado ou vazio, e o `scheduled` tem a trava `AUTOMACAO_ATIVA` do exemplo acima. O Worker no ar sem cron e sem a trava ligada não dispara nada sozinho.
3. **Teste real na hora:** um `curl -X POST` na URL com payload de exemplo, e `npx wrangler tail` em outra aba pra ver o log ao vivo. Nunca declare o Worker pronto sem ver uma requisição atravessar.
4. **Só depois do aluno aprovar o teste:** descomente o cron no `wrangler.jsonc`, redeploye, e o aluno liga a trava com `npx wrangler secret put AUTOMACAO_ATIVA` (valor `1`). São dois atos manuais dele, de propósito.
5. Aponte o webhook da plataforma de origem pra URL do Worker por último, depois do teste.

## Padrão híbrido (Worker na frente do n8n)

No fluxo híbrido do catálogo: o `fetch` valida, grava no D1 e repassa o payload pro webhook do n8n via `fetch()` dentro do `waitUntil`. Se o n8n não responder, o evento já está no D1; uma rotina `scheduled` reprocessa os pendentes. Marque no D1 uma coluna `processado` (0/1) e aqui sim um `UPDATE` pontual é aceitável, porque é flag de controle, não dado de negócio.
