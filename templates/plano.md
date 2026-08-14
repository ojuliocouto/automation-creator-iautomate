# Plano de automação: [NOME]

> Preenchido pela skill na Fase 4. Nenhuma construção começa antes deste plano ser aprovado.

## Objetivo de negócio
[Uma frase: o que essa automação resolve e pra quem.]

## Gatilho
[Evento, horário ou manual. Se webhook: de qual plataforma, qual evento exato.]

## Fluxo (passo a passo)
1. [Recebe X e valida Y]
2. [Grava Z]
3. [...]

## Plataforma e por quê
[n8n / Workers / híbrido, e o critério em uma frase, tirado de decisao-plataforma.md.]

## Componentes
[Se n8n: lista de nós na ordem. Se Worker: handlers, bindings, tabelas D1.]

## Credenciais necessárias
[Quais, e onde o aluno cria cada uma. Nunca valores, só nomes.]

## Tratamento de erro
- Se [passo X] falhar: [o que acontece, quem é avisado, onde].
- Idempotência: [como eventos repetidos são ignorados.]
- Rate limit: [tamanho do lote e espera, se houver envio em volume.]

## Plano de teste
1. [Teste com dado real do próprio aluno: qual dado, o que deve acontecer.]
2. [Caso de falha proposital: o que deve acontecer.]

## Critério de pronto
[Como saberemos que está funcionando. Ex: "boleto de teste gerado às 10h recebe mensagem às 10h30 no meu número".]

## Aprovação
[ ] Plano aprovado pelo aluno em [DATA]. Só então a Fase 6 começa.
