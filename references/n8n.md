# Módulo n8n: padrões de construção e deploy via API

Carregue este módulo somente depois que a decisão de plataforma cair em n8n.

## Convenções da casa

- **Nome do workflow:** `[PROJETO] O que faz`, ex: `[LOJA-X] Recuperação de boleto`. Instância com 40 workflows sem prefixo é onde automação vai pra sumir.
- **Um workflow, uma responsabilidade.** Fluxo que recebe webhook E manda relatório E qualifica lead são três workflows.
- **Credenciais sempre no cofre do n8n** (menu Credentials), nunca em campo de nó ou em código de nó Function. O workflow referencia a credencial pelo nome.
- **Todo workflow de produção tem Error Workflow configurado** (Settings do workflow, campo Error Workflow): um fluxo simples que recebe qualquer erro e avisa no grupo de operação com nome do workflow e mensagem do erro. Um único Error Workflow atende a instância inteira.

## Nós que resolvem 90% dos casos

| Necessidade | Nó |
|---|---|
| Receber evento externo | Webhook (method POST, response imediato) |
| Rodar em horário | Schedule Trigger (atenção ao fuso da instância) |
| Chamar qualquer API | HTTP Request |
| Decidir caminho | IF / Switch |
| Esperar (minutos a dias) | Wait |
| Processar lista em lotes | Loop Over Items (Split in Batches) + Wait entre lotes |
| Transformar dado | Set / Code |
| Deduplicar ou checar "já processei?" | Code ou consulta ao seu registro antes de agir |

## Padrões de montagem

**Webhook que responde rápido:** responda o webhook imediatamente (Respond to Webhook no início) e processe depois. Plataforma de pagamento que espera 30 segundos por resposta marca timeout e reenvia o evento, e aí você processa duplicado.

**Lote com respiro:** `Loop Over Items` com batch pequeno, `Wait` de segundos entre lotes, e `HTTP Request` com retry configurado em NO MÁXIMO 1 tentativa extra com intervalo. No primeiro 429, o fluxo para e o Error Workflow avisa. Insistir contra rate limit é o jeito mais rápido de perder uma chave de API por 24h.

**Idempotência prática:** mantenha um registro dos IDs de evento já processados (Data Table do n8n, banco ou planilha). Primeiro nó depois do webhook: consulta o ID; se existe, encerra silenciosamente.

## Gotchas de quem já apanhou

- **O retry de execução usa a versão salva DENTRO da execução, não o workflow atual.** Corrigiu o workflow e quer reprocessar um evento que falhou? Não use o botão de retry: pegue o payload original da execução e reenvie pro webhook.
- **Nunca mexa no banco interno do n8n como arquivo.** Se algum dia precisar de manutenção no SQLite, é comando SQL com a instância parada, e backup antes.
- **Wait longo + instância reiniciada:** execuções em Wait sobrevivem a restart, mas teste esse cenário antes de confiar uma régua de dias a ele.
- **Fuso:** confirme `GENERIC_TIMEZONE` da instância antes de agendar qualquer coisa. Agendou 8h e chegou 5h: é UTC vazando.

## Deploy via API

A API REST do n8n cria workflows programaticamente. Autenticação por header `X-N8N-API-KEY`.

Endpoints que a skill usa:

| Ação | Chamada |
|---|---|
| Validar conexão | `GET {N8N_URL}/api/v1/workflows?limit=1` |
| Criar workflow | `POST {N8N_URL}/api/v1/workflows` (corpo: `name`, `nodes`, `connections`, `settings`) |
| Conferir o criado | `GET {N8N_URL}/api/v1/workflows/{id}` |

**Regras do deploy:**
1. Monte o JSON completo do workflow (nós + conexões) localmente e mostre o dry-run ao aluno: nome, gatilho, lista de nós, credenciais referenciadas.
2. Só depois do sim, chame `python3 ~/.claude/skills/automation-creator-iautomate/scripts/deploy_n8n.py`, que valida a credencial com uma requisição real, cria o workflow e **não ativa**. Sem terminal interativo, a flag `--confirmado-pelo-aluno` representa o sim do aluno no chat, e só pode ser usada depois dele.
3. A API pode recusar nomes de nó ou parâmetros de versões diferentes do n8n. Se der 400, leia a mensagem de erro: ela aponta o campo. Corrija o JSON, não tente na força bruta.
4. Credenciais NÃO são criadas via API por esta skill: o aluno cria no cofre do n8n pela interface, e o workflow referencia pelo nome. Ensine isso como boa prática de segurança.
5. Depois de criado, instrua o aluno: abrir o workflow na interface, revisar nó a nó, executar manualmente com dado de teste próprio, e só então ativar (em versões recentes do n8n o botão pode se chamar "Publish" em vez de "Active"; é a mesma ação).
6. Ensine o aluno a usar a aba **Executions** do workflow: é lá que se vê cada execução, o dado que passou em cada nó e onde falhou. Depurar por Executions é a habilidade número um de quem mantém automação.
