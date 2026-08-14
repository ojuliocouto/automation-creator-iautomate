# Setup Cloudflare para automações

Guia pra quem nunca usou Cloudflare Workers. Sem pressupor conhecimento de linha de comando além do básico.

## 1. O que você vai ter no final

Ao terminar este guia você vai ter:

- Uma conta Cloudflare criada e ativa.
- O Node.js instalado na sua máquina.
- O wrangler (a ferramenta de linha de comando da Cloudflare) instalado e logado na sua conta.
- Um Worker de teste rodando de verdade, numa URL pública, provando que o ambiente está pronto pra construir automações.

Isso é pré-requisito. Só depois disso faz sentido seguir pro resto da skill e construir a automação em si.

## 2. Criar a conta Cloudflare

1. Acesse cloudflare.com e clique em "Sign Up" (ou "Cadastre-se").
2. Use um e-mail que você acessa com frequência, você vai precisar confirmar o cadastro por lá.
3. Confirme o e-mail clicando no link que a Cloudflare manda.
4. Pronto, sua conta já está ativa. Não precisa cadastrar cartão de crédito pra nada do que vamos fazer aqui.

Sobre o plano gratuito: ele cobre 100 mil requisições por dia, o que sobra pra automação de aluno (webhook de formulário, integração com WhatsApp, agendamento simples). Mas dois limites do free costumam pegar antes do número de requisições, então grave estes:

- **10 ms de CPU por requisição** (e por disparo de cron). Isso conta só processamento, não espera de rede, então chamada a API externa não consome. Mas processamento pesado (criptografia, parsing de arquivo grande) pode estourar.
- **5 Cron Triggers por conta.** Se cada automação sua tiver um cron próprio, o teto chega rápido; agrupe rotinas no mesmo Worker quando fizer sentido.

Plano pago só entra quando um desses três limites virar problema real.

## 3. Instalar o Node.js

O wrangler roda em cima do Node.js, então primeiro precisamos dele instalado. A forma recomendada é via nvm (Node Version Manager), porque evita problema de permissão que dá dor de cabeça depois.

### 3.1 Instalar o nvm

Abra o terminal e rode:

```
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.6/install.sh | bash
```

Depois feche o terminal e abra de novo (ou rode `source ~/.zshrc` se estiver no Mac com zsh). Isso carrega o nvm no seu terminal.

### 3.2 Instalar o Node LTS

```
nvm install --lts
nvm use --lts
```

LTS quer dizer "Long Term Support", a versão mais estável, é sempre essa que você quer usar.

### 3.3 Conferir a instalação

```
node --version
npm --version
```

Se aparecer um número de versão nos dois comandos, está instalado corretamente.

## 4. Instalar o wrangler

Wrangler é a ferramenta de linha de comando que fala com a Cloudflare: cria projeto, faz deploy, gerencia banco, gerencia segredo, tudo passa por ela.

```
npm install -g wrangler
```

O `-g` instala de forma global, ou seja, o comando `wrangler` fica disponível em qualquer pasta do seu terminal, não só dentro de um projeto.

Confira se instalou certo:

```
wrangler --version
```

Se aparecer a versão, seguimos.

## 5. Fazer login (wrangler login)

```
wrangler login
```

Isso abre uma aba no seu navegador padrão pedindo pra você autorizar o wrangler a acessar sua conta Cloudflare, via OAuth. Clique em autorizar. Depois disso o terminal confirma o login e você pode fechar a aba.

### Aviso importante

Se você já tiver uma variável de ambiente `CLOUDFLARE_API_TOKEN` configurada no seu shell (de algum tutorial antigo, por exemplo), ela vai atrapalhar o login por OAuth, porque o wrangler prioriza o token e ignora o fluxo do navegador. Antes de rodar `wrangler login`, confira se ela existe (sem imprimir o valor no terminal, que segredo não se exibe):

```
[ -n "$CLOUDFLARE_API_TOKEN" ] && echo "definida" || echo "nao definida"
```

Se aparecer "definida", remova a variável da sessão atual com:

```
unset CLOUDFLARE_API_TOKEN
```

E se ela estiver definida no seu `~/.zshrc` ou `~/.bashrc` de forma permanente, comente ou apague a linha lá também, senão ela volta toda vez que você abrir um terminal novo.

## 6. Criar e publicar seu primeiro Worker de teste

Esse passo serve só pra provar que o ambiente inteiro está funcionando, do zero até uma URL pública no ar.

```
npm create cloudflare@latest
```

O comando vai fazer algumas perguntas:

1. Nome do projeto: pode ser algo como `meu-teste`.
2. Tipo de projeto: escolha a opção "Hello World" (worker simples, sem framework).
3. Se pergunta sobre TypeScript, pode escolher que sim ou não, não importa pro teste.
4. Se pergunta se quer fazer deploy agora, pode dizer que sim, ou fazer no passo seguinte manualmente.

Se ele não fez o deploy automático, entre na pasta do projeto criado e rode:

```
npx wrangler deploy
```

Ao final, o terminal imprime uma URL parecida com `https://meu-teste.SEU-SUBDOMINIO.workers.dev`. Abra essa URL no navegador. Se aparecer "Hello World" (ou texto parecido), seu ambiente está funcionando de ponta a ponta.

### A URL workers.dev já serve pra produção

Importante entender isso: a URL `*.workers.dev` não é só um ambiente de teste, ela já é uma URL de produção real, com HTTPS, CDN global da Cloudflare e a mesma infraestrutura de qualquer domínio próprio. Pra maioria das automações de aluno (webhook, integração, endpoint de API) essa URL já é suficiente pra colocar em produção. Domínio próprio (tipo `automacao.seudominio.com.br`) é opcional, só faz sentido quando o projeto já tem um domínio configurado na Cloudflare e você quer usar ele por identidade visual ou organização.

## 7. Conceitos mínimos que você vai usar depois

Esses conceitos vão aparecer nas próximas etapas da skill. Não precisa dominar agora, só saber o que cada um faz:

**Fetch handler**
É a função que recebe uma requisição HTTP e devolve uma resposta. É o coração de um webhook: quando uma ferramenta externa (Hotmart, WhatsApp, formulário) manda uma requisição pro seu Worker, é o fetch handler que processa e responde.

**Scheduled handler**
É a função que roda sozinha em intervalos definidos, tipo um cron job. Serve pra automação que precisa rodar periodicamente, por exemplo, checar um status a cada 10 minutos, sem depender de nenhuma requisição externa disparar.

**KV (Workers KV)**
É um banco de chave e valor, simples e rápido. Serve pra guardar coisa pequena e sem muita estrutura, tipo um token, uma contagem, um cache de resposta. Não é feito pra dado relacional nem consulta complexa.

**D1**
É um banco de dados SQLite gerenciado pela Cloudflare. Serve quando a automação precisa de tabela de verdade, com relação entre dados, consulta com filtro, histórico. É o passo natural quando o KV fica pequeno demais pro que você precisa guardar.

**Secrets**
São variáveis sensíveis (chave de API, token, senha) que ficam fora do código, guardadas de forma criptografada pela própria Cloudflare. Você define com:

```
wrangler secret put NOME_DA_CHAVE
```

Ele vai pedir o valor no terminal, digite e aperte enter. Nunca, em hipótese nenhuma, coloque chave de API direto no código do Worker. Se o código for pra um repositório público ou compartilhado, a chave vaza junto.

## 8. Checklist final

Antes de seguir pro resto da skill, confirme os dois pontos abaixo:

- [ ] Rodar `wrangler whoami` e ver seu e-mail e sua conta Cloudflare aparecendo corretamente.
- [ ] O Worker de teste (`meu-teste`) está no ar, e a URL `*.workers.dev` abre no navegador mostrando a resposta esperada.

Se os dois itens estão confirmados, o ambiente está pronto.

## 9. Erros comuns

**npm reclama de permissão ao instalar o wrangler (`EACCES`)**
Isso acontece quando o Node foi instalado direto pelo instalador do site (sem nvm) e o npm tenta escrever em pasta de sistema. A solução é reinstalar o Node via nvm, como no passo 3. O nvm instala tudo dentro da sua pasta de usuário, então nunca precisa de permissão de administrador pra instalar pacote global.

**O login abre o navegador errado**
Se você tem mais de um navegador instalado e o `wrangler login` abre um que você não usa (e não está logado em lugar nenhum), copie a URL que aparece no terminal e cole manualmente no navegador que você usa normalmente.

**Deploy funciona mas vai parar na conta errada**
Se você tem mais de uma conta Cloudflare (por exemplo, uma pessoal e uma de cliente), o wrangler pode perguntar qual conta usar no momento do deploy, ou pode usar a última que você autenticou sem avisar. Pra conferir em qual conta você está autenticado agora:

```
wrangler whoami
```

Se estiver na conta errada, rode `wrangler logout` e depois `wrangler login` de novo, escolhendo a conta certa no navegador. Quem tem mais de uma conta deve sempre conferir com `wrangler whoami` antes de rodar qualquer deploy, pra não publicar Worker na conta errada.
