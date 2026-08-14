# Catálogo de padrões IAutomate

Padrões testados em operação real de infoproduto e agência. Cada um já quebrou de todas as formas possíveis; o desenho abaixo carrega as correções. Use como esqueleto e adapte, nunca copie cego: o levantamento da Fase 1 manda.

Formato de cada padrão: quando usar, gatilho, fluxo, pontos que sempre quebram, plataforma padrão.

---

## 1. Recuperação de carrinho e boleto

**Quando:** aluno vende por Hotmart, Kiwify ou similar e quer recuperar quem gerou boleto ou abandonou checkout.
**Gatilho:** webhook da plataforma (evento de boleto gerado / carrinho abandonado).
**Fluxo:**
1. Webhook recebe o evento e valida a assinatura ou token da plataforma.
2. Grava o evento (banco ou planilha) ANTES de qualquer outra coisa: se o resto falhar, o lead não se perde.
3. Espera o tempo definido (ex: 30 min pro primeiro toque, 24h pro segundo).
4. **Antes de cada envio, consulta se a pessoa já comprou.** Mandar "finalize sua compra" pra quem já pagou queima a marca.
5. Envia a mensagem (WhatsApp ou e-mail) e registra o envio.
**Sempre quebra em:** falta da checagem do passo 4; webhook duplicado da plataforma (trate por idempotência: se o evento com aquele ID já foi processado, ignore); fuso horário errado no agendamento.
**Plataforma:** n8n. Se o volume de webhook for alto ou a venda não puder se perder nunca, Worker na frente (padrão híbrido).

## 2. Régua de mensagens de lançamento

**Quando:** aquecimento e conversão em lançamento: sequência de mensagens agendadas pra grupos ou lista, coordenada com o calendário do evento.
**Gatilho:** agenda (data e hora de cada mensagem, definidas num "cardápio" que o time aprova antes).
**Fluxo:**
1. A fonte da verdade é um documento ou planilha com TODAS as mensagens, horários e destinos, aprovado antes de agendar qualquer coisa.
2. O fluxo agenda os envios pela API da ferramenta de disparo em grupos.
3. Cada envio agendado é registrado num log próprio (a maioria das ferramentas não tem endpoint pra listar o que está agendado; seu log é a única fonte de conferência).
4. Uma rotina diária compara cardápio vs log e avisa num grupo de operação se algo não bate.
**Sempre quebra em:** horário em UTC vs Brasília (padronize: agende em UTC, exiba em Brasília); mensagem editada no documento depois de agendada (por isso o passo 4 existe); ferramenta de disparo bloqueando por excesso de requisições (envie o agendamento em ritmo lento, nunca em rajada).
**Plataforma:** n8n.

## 3. Webhook de venda: acesso e boas-vindas

**Quando:** venda aprovada precisa disparar entrega: acesso, tag no CRM, mensagem de boas-vindas, entrada em grupo.
**Gatilho:** webhook de compra aprovada.
**Fluxo:**
1. Valida que o evento é de compra APROVADA (as plataformas mandam vários status pelo mesmo webhook; filtre explícito).
2. Grava o comprador no seu registro antes de tudo.
3. Executa as entregas em passos independentes: tag no CRM, boas-vindas, acesso. Se um falhar, os outros não podem falhar junto.
4. Falhou algum passo: avisa no grupo de operação com nome e o passo que falhou, pra correção manual.
**Sempre quebra em:** tratar "aguardando pagamento" como venda; boas-vindas duplicada por webhook reenviado (idempotência de novo); depender de campo que só existe em um dos meios de pagamento.
**Plataforma:** híbrido se o volume do lançamento for grande (Worker recebe e enfileira); n8n puro em operação perpétua de volume normal.

## 4. Alerta de evento crítico em tempo real

**Quando:** reembolso, chargeback, cancelamento, erro de integração: coisas que o dono precisa saber na hora, não no relatório do fim do mês.
**Gatilho:** webhook do evento.
**Fluxo:** valida, formata mensagem curta com o essencial (quem, o quê, valor, link direto pra tratar) e envia pro grupo de operação. Nada de e-mail: e-mail é onde alerta vai pra morrer.
**Sempre quebra em:** alerta genérico sem link direto (aviso que dá trabalho de investigar é aviso ignorado); mandar alerta demais (se tudo é urgente, nada é: alerta em tempo real é só pro que exige ação hoje).
**Plataforma:** n8n. É o padrão mais simples do catálogo e o melhor primeiro projeto de aluno.

## 5. Disparo em massa segmentado

**Quando:** enviar mensagem pra uma lista ou conjunto de grupos.
**Gatilho:** manual (sempre manual: disparo em massa nunca dispara sozinho).
**Fluxo:**
1. Carrega a lista e segmenta.
2. Processa em lotes pequenos com espera entre lotes (comece conservador: dezenas por lote, espera de segundos a minutos).
3. Registra cada envio com status.
4. No primeiro erro de limite (429 ou bloqueio), PARA e avisa. Não insiste.
**Sempre quebra em:** rajada sem espera (bloqueio da conta, e conta de WhatsApp bloqueada em lançamento é tragédia); lista com duplicados; reprocessar a lista inteira após falha no meio (retome do ponto, pelo log do passo 3).
**Plataforma:** n8n. **Regra da casa: o workflow nasce desativado e cada disparo é iniciado por gente.**

## 6. Qualificação e roteamento de lead

**Quando:** lead entra (formulário, anúncio, conversa) e precisa ser classificado e roteado: pro CRM, pro atendente, pra régua certa.
**Gatilho:** webhook do formulário ou da ferramenta de captação.
**Fluxo:** normaliza os dados (telefone com DDI, e-mail minúsculo), aplica o critério de score ou classificação (pode ser regra fixa ou um passo de IA), grava no CRM com a tag, e dispara a ação do segmento.
**Sempre quebra em:** telefone em formato variado (normalize SEMPRE antes de gravar); critério de qualificação que só existe na cabeça do dono (escreva o critério no plano); lead caro de anúncio se perdendo quando o CRM está fora (grave localmente primeiro, sincronize depois).
**Plataforma:** n8n; passo de IA via nó de LLM quando a classificação é por texto livre.

## 7. Relatório recorrente de operação

**Quando:** métricas que o time precisa ver todo dia sem abrir dashboard: vendas de ontem, leads do dia, erros de automação.
**Gatilho:** cron (ex: todo dia 8h, horário de Brasília).
**Fluxo:** coleta das fontes (APIs, banco), monta UMA mensagem compacta e legível, envia pro grupo. Se uma fonte falhar, o relatório sai mesmo assim com "fonte X indisponível": relatório que não chega por causa de uma fonte quebrada morre em silêncio.
**Sempre quebra em:** relatório longo que ninguém lê (uma tela de celular é o limite); cron em UTC despercebido (8h UTC é 5h em Brasília); acumular várias mensagens em vez de uma.
**Plataforma:** n8n pra coleta rica; Worker com cron trigger quando é leve e precisa ser à prova de VPS caída.

---

## Blocos transversais (aplique em qualquer padrão)

- **Idempotência:** todo consumo de webhook confere "esse evento já foi processado?" antes de agir. Plataformas reenviam eventos, e reenvio sem idempotência vira mensagem duplicada pro cliente.
- **Registrar antes de processar:** dado que importa é gravado no momento em que chega, não depois do processamento dar certo.
- **Alerta de falha:** todo fluxo que toca cliente ou dinheiro tem um caminho de erro que avisa gente de verdade num grupo.
- **Teste com dado real próprio:** o primeiro teste de qualquer fluxo de mensagem vai pro número ou e-mail do próprio aluno.
