# Setup do n8n: guia para quem ainda não tem instância

Este guia é para quem vai construir automações com esta skill e ainda não tem uma instância n8n rodando. Sem instância, não tem onde publicar workflow, não tem URL pra webhook e não tem API key pra integrar. É o primeiro passo, antes de qualquer automação.

## 1. Qual caminho escolher

**Aviso que muda a escolha:** a API pública do n8n, que esta skill usa pra criar workflows, **não funciona no trial gratuito do n8n Cloud**. No Cloud, ela só é liberada a partir do plano Starter pago. Se você não quer pagar agora, vá de VPS (Caminho B): a versão Community self-hosted tem a API completa e de graça.

| Critério | n8n Cloud | VPS com Docker |
|---|---|---|
| Dificuldade de setup | Baixa, conta pronta em minutos | Média, exige linha de comando |
| Custo | Plano pago em euro, mensal (a API exige plano pago) | Hostinger a partir de ~R$ 30/mês em plano anual promocional; DigitalOcean com 2 GB sai ~US$ 12/mês |
| Manutenção | Zero, a n8n cuida de tudo | Você atualiza, monitora e faz backup |
| Domínio próprio | Limitado ao subdomínio da n8n (ou custom domain nos planos pagos) | Total, você usa seu próprio domínio |
| Limite de execuções | Depende do plano | Sem limite artificial, só o hardware |

Critério de decisão honesto: se você está começando agora e quer validar se automação faz sentido pro seu negócio, vá de n8n Cloud. É rápido, não exige conhecimento de servidor e você testa sem se comprometer com infraestrutura. Se você já vive de automação, atende clientes ou vai rodar volume alto de execuções, vá de VPS: o custo por execução cai muito e você tem controle total sobre domínio, dados e limites.

Não existe caminho errado aqui. Dá pra começar no Cloud e migrar pra VPS depois, quando o volume justificar.

## 2. Caminho A: n8n Cloud

1. Acesse n8n.io e clique em "Start for free" ou "Get started".
2. Crie a conta com e-mail e senha, ou entre com Google/Microsoft.
3. Escolha o plano. Existe um trial gratuito de 14 dias, mas lembre do aviso da seção 1: **durante o trial a API pública fica bloqueada**, então pra usar esta skill no Cloud você precisa do plano Starter (ou superior) ativo. O trial serve pra conhecer a interface, não pra integrar.
4. Após o cadastro, a n8n provisiona sua instância automaticamente. Isso leva de 1 a 3 minutos.
5. Você recebe uma URL própria, no formato `https://seunome.app.n8n.cloud`. Essa é a URL da sua instância, é ela que você vai usar como `N8N_URL`.
6. Faça o primeiro login nessa URL e complete o onboarding (nome, caso de uso, etc.). Pode pular as perguntas opcionais.
7. Para gerar a API key: dentro do n8n, clique no seu avatar (canto inferior esquerdo) e vá em "Settings".
8. No menu de Settings, clique em "n8n API".
9. Clique em "Create an API key".
10. Dê um nome pra key (exemplo: "automation-creator") e defina uma data de expiração, ou deixe sem expiração se for uso contínuo.
11. Copie a key imediatamente. Ela só aparece uma vez, na tela de criação. Se perder, precisa gerar outra.
12. Guarde a URL da instância e a API key: você vai usar as duas no passo 4 deste guia.

## 3. Caminho B: VPS com Docker

Dois provedores testados e recomendados: Hostinger e DigitalOcean. Os dois funcionam bem, a diferença é preço e familiaridade com a interface.

### 3.1 Provisionar o servidor

**Hostinger:**
1. Acesse o painel da Hostinger e vá em "VPS".
2. Escolha um plano VPS (o plano de entrada já roda o n8n tranquilo).
3. Na etapa de escolha do sistema operacional/template, procure por "Docker" ou "n8n" na lista de templates prontos. **Atenção à bifurcação:** se você escolher o template **n8n** da Hostinger, ele já instala o n8n completo, com proxy e HTTPS próprios. Nesse caso, pule as seções 3.2 a 3.4 inteiras e vá direto pra seção 4 (instalar por cima duplica o n8n na porta 5678 e o proxy briga com o Caddy). As seções 3.2 a 3.4 são só pra quem escolheu template **Docker puro** ou Ubuntu limpo.
4. Finalize a contratação e aguarde o provisionamento (leva alguns minutos).
5. Anote o IP público do servidor, que aparece no painel.

**DigitalOcean:**
1. Crie uma conta em digitalocean.com.
2. Clique em "Create" e depois "Droplets".
3. Escolha a imagem "Ubuntu 24.04 (LTS) x64".
4. Escolha um plano com no mínimo 2 GB de RAM. Abaixo disso o n8n engasga ou o container reinicia sozinho por falta de memória.
5. Escolha a região mais próxima do seu público (Brasil: geralmente São Paulo).
6. Defina autenticação por senha ou, de preferência, chave SSH.
7. Clique em "Create Droplet" e aguarde o provisionamento.
8. Anote o IP público que aparece no painel.

### 3.2 Registro DNS

Antes de instalar, crie o registro DNS no seu domínio, no provedor onde ele está hospedado (Cloudflare, Registro.br, etc.):

- Tipo: A
- Nome: `n8n` (isso cria `n8n.seudominio.com.br`)
- Valor: o IP público do seu servidor (anotado no passo anterior)
- TTL: automático ou 3600

Esse registro pode levar de alguns minutos até algumas horas pra propagar, dependendo do provedor. Não é erro, é só esperar.

### 3.3 Instalação via Docker Compose

Conecte no servidor via SSH:

```
ssh root@SEU_IP_AQUI
```

Instale o Docker, caso o template já não venha com ele:

```
curl -fsSL https://get.docker.com | sh
```

Crie uma pasta pro projeto e entre nela:

```
mkdir -p ~/n8n && cd ~/n8n
```

Crie o arquivo `docker-compose.yml` com o conteúdo abaixo:

```yaml
services:
  n8n:
    image: n8nio/n8n:2.35.3
    restart: unless-stopped
    ports:
      - "127.0.0.1:5678:5678"
    environment:
      - N8N_HOST=n8n.seudominio.com.br
      - N8N_PROTOCOL=https
      - WEBHOOK_URL=https://n8n.seudominio.com.br/
      - GENERIC_TIMEZONE=America/Sao_Paulo
      - N8N_PORT=5678
    volumes:
      - n8n_data:/home/node/.n8n

volumes:
  n8n_data:
```

Pontos importantes desse arquivo:

- `ports` está mapeado só em `127.0.0.1`, ou seja, o n8n não fica exposto direto na internet. Quem expõe é o Caddy, no passo seguinte.
- `WEBHOOK_URL` precisa terminar com barra e bater exatamente com o domínio que você vai usar. Esse é o valor que o n8n usa pra montar a URL dos webhooks, é o erro mais comum de configuração.
- `n8n_data` é um volume nomeado, garante que seus workflows e credenciais sobrevivem a updates e restarts do container.
- A imagem está fixada numa versão exata de propósito: `latest` e `stable` seguem pra próxima major sozinhos (o n8n 3 já está em release candidate) e podem quebrar a instância num update. Pra atualizar, troque o número da tag e rode `docker compose pull && docker compose up -d`.

Suba o container:

```
docker compose up -d
```

### 3.4 Proxy reverso com Caddy

O Caddy resolve HTTPS automático sem você mexer em certificado. Instale pelo repositório oficial (Ubuntu/Debian):

```
sudo apt install -y debian-keyring debian-archive-keyring apt-transport-https curl
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | sudo gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | sudo tee /etc/apt/sources.list.d/caddy-stable.list
sudo apt update
sudo apt install caddy
```

Ou, se preferir via Docker, adicione um serviço `caddy` no mesmo `docker-compose.yml`. Pra simplificar, aqui vamos de instalação nativa.

Crie o arquivo `/etc/caddy/Caddyfile` com o conteúdo:

```
n8n.seudominio.com.br {
    reverse_proxy 127.0.0.1:5678
}
```

Recarregue a configuração (sem derrubar o serviço):

```
sudo systemctl reload caddy
```

O Caddy detecta o domínio no Caddyfile, emite o certificado HTTPS automaticamente via Let's Encrypt e já começa a servir o n8n em `https://n8n.seudominio.com.br`. Não precisa configurar mais nada de certificado.

## 4. Checklist final de validação

Depois de qualquer um dos dois caminhos, valide nesta ordem:

1. Acesse a URL da sua instância no navegador (`https://seunome.app.n8n.cloud` ou `https://n8n.seudominio.com.br`). A tela de setup inicial deve aparecer.
2. **Crie a conta owner IMEDIATAMENTE**, antes de qualquer outra coisa: nome, e-mail e senha. Enquanto a tela de setup está aberta na internet, qualquer pessoa que chegar na URL primeiro vira dona da instância. Não deixe pra depois.
3. Gere a API key seguindo o passo 2 (Settings, n8n API, Create an API key), caso ainda não tenha feito.
4. Guarde a URL e a key como variáveis de ambiente, pra qualquer script ou automação usar sem hardcode.

No macOS, com zsh, adicione ao `~/.zshrc`:

```
export N8N_URL="https://n8n.seudominio.com.br"
export N8N_API_KEY="sua_api_key_aqui"
```

Depois rode `source ~/.zshrc` pra carregar na sessão atual.

No Linux ou Windows com WSL, usando bash, adicione ao `~/.bashrc`:

```
export N8N_URL="https://n8n.seudominio.com.br"
export N8N_API_KEY="sua_api_key_aqui"
```

Depois rode `source ~/.bashrc`.

**Se o Claude Code já estava aberto quando você criou as variáveis, feche e abra de novo.** O processo que já estava rodando não enxerga variável nova; só sessão iniciada depois do export.

Teste se a API responde:

```
curl -s "$N8N_URL/api/v1/workflows" -H "X-N8N-API-KEY: $N8N_API_KEY"
```

Se voltar uma lista em JSON (mesmo vazia), a instância está pronta pra automação.

## 5. Erros comuns e correção

**Porta 5678 fechada no firewall.** Se você acessa direto por IP e porta (sem passar pelo Caddy) e não conecta, confira o firewall do servidor. Na Hostinger e na DigitalOcean, normalmente é `ufw`:

```
sudo ufw allow 80
sudo ufw allow 443
```

Não é necessário abrir a porta 5678 pra fora, porque o Caddy já cuida do tráfego externo nas portas 80 e 443. Se o n8n estiver exposto direto na 5678 sem Caddy, aí sim libere ela, mas o recomendado é sempre passar pelo proxy.

**Webhook não chega.** Quase sempre é `WEBHOOK_URL` errada no `docker-compose.yml`. Ela precisa ser exatamente a URL pública, com `https://` e barra no final, igual ao domínio configurado no Caddy. Depois de corrigir, recrie o container:

```
docker compose down
docker compose up -d
```

**DNS ainda propagando.** Se você criou o registro A e a URL não resolve ainda, ou o Caddy não consegue emitir o certificado, espere. Propagação de DNS pode levar de minutos a algumas horas. Não é erro de configuração, é só tempo. Teste com:

```
dig n8n.seudominio.com.br
```

Quando o IP retornado bater com o do seu servidor, está propagado.

**Container reiniciando por falta de RAM.** Se `docker compose ps` mostra o container do n8n em loop de restart, rode `docker logs` no container pra confirmar:

```
cd ~/n8n && docker compose logs n8n
```

Se o log mostrar erro de memória, o servidor está subdimensionado. O mínimo recomendado é 2 GB de RAM só pro n8n; se o servidor já roda outras coisas, suba pra 4 GB ou mais.
