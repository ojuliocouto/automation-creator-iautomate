# Decisão de plataforma: n8n, Workers, ou os dois

Essa é a decisão que separa quem opera ferramenta de quem faz arquitetura. Não existe plataforma melhor: existe plataforma certa pro problema. Apresente o critério ao aluno antes de decidir.

## Regra de bolso

**Comece pelo n8n, saia dele quando doer.** Pra maioria das automações de infoproduto e agência (integrar plataformas, reagir a webhook, régua de mensagens, mover dado de A pra B), o n8n resolve mais rápido, o aluno enxerga o fluxo, e debugar é visual. Workers entram quando o problema tem cara de código, escala ou disponibilidade.

## Quando é n8n

| Sinal | Por quê |
|---|---|
| Integra 2 ou mais SaaS (CRM, Hotmart, planilha, WhatsApp) | Os nós prontos economizam horas de leitura de documentação |
| O fluxo muda com frequência | Editar visualmente é mais rápido que redeployar código |
| Quem vai manter não programa | O time consegue abrir, entender e ajustar |
| Precisa de espera longa no meio (aguardar 2 dias e mandar follow-up) | O nó Wait resolve nativo; em Worker isso vira infraestrutura |
| Volume até alguns milhares de execuções/dia | Dentro do confortável de uma instância bem dimensionada |

## Quando é Cloudflare Workers

| Sinal | Por quê |
|---|---|
| Endpoint público que NÃO PODE cair (webhook de pagamento, por exemplo) | Worker roda na borda, sem servidor seu pra manter; n8n em VPS cai junto com a VPS |
| Alta escala ou picos (lançamento com milhares de hits em minutos) | Escala automática, sem engasgar sua instância |
| Lógica é essencialmente código (parsing, cálculo, validação, resposta rápida) | Escrever 30 linhas de JS é mais limpo que 15 nós |
| Precisa guardar dado estruturado | D1 (banco SQL gerenciado) com padrão append-only: registrar eventos, nunca sobrescrever |
| Custo por execução importa | Plano free cobre 100 mil requisições/dia |

## O padrão híbrido (o mais usado na prática)

Os dois juntos costumam ser a resposta madura:

**Worker na frente, n8n atrás.** O Worker recebe o webhook crítico (venda, evento de pagamento), valida, grava o evento no D1 (pra nunca perder), responde 200 imediatamente, e repassa pro n8n processar com calma. Se o n8n estiver fora do ar por 10 minutos, nenhum evento se perde: está tudo no banco.

Use esse padrão sempre que a resposta pra "o que acontece se falhar?" da Fase 1 for "perder uma venda" ou "perder um lead pago".

## Anti-padrões (corte na hora)

- **Worker pra fluxo de mensagens com esperas de dias:** vira gambiarra de cron e estado. Isso é n8n.
- **n8n como endpoint público de altíssimo volume:** a instância engasga no pico do lançamento, exatamente quando não pode.
- **Dado importante guardado só em variável de workflow ou KV:** dado que importa vai pra banco (D1 ou o banco que o aluno já tem), em modo append-only. Contador simples pode ficar em KV.
- **Reescrever em Worker o que já funciona no n8n só porque "código é mais profissional":** não é. Profissional é o que o time consegue manter.
