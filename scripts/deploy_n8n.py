#!/usr/bin/env python3
"""Cria um workflow na instância n8n do aluno, SEMPRE desativado.

Uso:
    python3 deploy_n8n.py caminho/do/workflow.json [--confirmado-pelo-aluno]

O JSON deve conter: name, nodes, connections (formato de workflow do n8n).
O script:
  1. Valida a credencial com uma requisição real antes de qualquer coisa.
  2. Mostra o resumo (dry-run) do que vai criar.
  3. Exige confirmação: digitada, no terminal; ou a flag --confirmado-pelo-aluno,
     que um agente só pode usar DEPOIS do aluno aprovar explicitamente no chat.
  4. Cria via POST /api/v1/workflows, sem ativar.
  5. Confere por GET que o workflow existe e está inativo, e imprime o link.

A ativação é SEMPRE manual, na interface, depois de revisar. Isso é regra
do método, não limitação técnica: automação que envia mensagem nunca deve
nascer ligada.
"""
import json
import os
import sys
import urllib.error
import urllib.request

FLAG_CONFIRMACAO = "--confirmado-pelo-aluno"


def api(url: str, key: str, path: str, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        f"{url}/api/v1{path}",
        data=data,
        headers={
            "X-N8N-API-KEY": key,
            "Accept": "application/json",
            "Content-Type": "application/json",
        },
        method="POST" if payload is not None else "GET",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())


def validar_conexao(url: str, key: str) -> bool:
    """Preflight real: chama a API antes de mostrar qualquer dry-run."""
    try:
        api(url, key, "/workflows?limit=1")
        return True
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            print(f"ERRO {e.code}: API key inválida, expirada ou sem permissão.")
            if ".app.n8n.cloud" in url:
                print("Se você está no trial do n8n Cloud: a API não é liberada no")
                print("trial, só a partir do plano Starter. Veja setup-n8n.md, seção 1.")
        else:
            print(f"ERRO HTTP {e.code} ao conectar na instância.")
        return False
    except urllib.error.URLError as e:
        print(f"ERRO de conexão: {e.reason}")
        print("Confira se a N8N_URL está certa e se a instância está no ar.")
        return False
    except json.JSONDecodeError:
        print("A URL respondeu, mas não com a API do n8n.")
        print("Confira se a N8N_URL aponta pra raiz da instância (sem /api no final).")
        return False


def confirmar() -> bool:
    """Gate humano. No terminal: digitar CRIAR. Sem terminal (agente rodando):
    exige a flag, que só pode ser usada após aprovação explícita do aluno no chat."""
    if sys.stdin.isatty():
        return input("Digite CRIAR para confirmar: ").strip() == "CRIAR"
    if FLAG_CONFIRMACAO in sys.argv:
        print(f"Confirmação recebida via {FLAG_CONFIRMACAO} (aprovada pelo aluno no chat).")
        return True
    print("Sem terminal interativo. A confirmação tem que vir do aluno, no chat.")
    print(f"Depois do sim explícito dele, rode de novo com: {FLAG_CONFIRMACAO}")
    return False


def main() -> int:
    args = [a for a in sys.argv[1:] if a != FLAG_CONFIRMACAO]
    if len(args) != 1:
        print(f"Uso: python3 deploy_n8n.py caminho/do/workflow.json [{FLAG_CONFIRMACAO}]")
        return 1

    url = os.environ.get("N8N_URL", "").strip().rstrip("/")
    key = os.environ.get("N8N_API_KEY", "").strip()
    if not url or not key:
        print("N8N_URL e N8N_API_KEY precisam estar no ambiente.")
        print("Rode antes: python3 ~/.claude/skills/automation-creator-iautomate/scripts/validar_credencial.py")
        return 1

    try:
        with open(args[0], encoding="utf-8") as f:
            wf = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"Não consegui ler o JSON do workflow: {e}")
        return 1

    faltando = [c for c in ("name", "nodes", "connections") if c not in wf]
    if faltando:
        print(f"JSON incompleto, faltam os campos: {', '.join(faltando)}")
        return 1
    if not isinstance(wf["nodes"], list) or not all(isinstance(n, dict) for n in wf["nodes"]):
        print("Campo 'nodes' inválido: precisa ser uma lista de objetos de nó.")
        return 1

    # Preflight de credencial ANTES de qualquer dry-run.
    if not validar_conexao(url, key):
        return 1

    # A API de criação aceita apenas estes campos (lista branca de propósito:
    # 'active' nunca é enviado, o workflow nasce desativado).
    corpo = {
        "name": wf["name"],
        "nodes": wf["nodes"],
        "connections": wf["connections"],
        "settings": wf.get("settings", {}),
    }

    gatilhos = [n.get("name", "?") for n in wf["nodes"]
                if "trigger" in n.get("type", "").lower()
                or "webhook" in n.get("type", "").lower()]
    credenciais = sorted({c.get("name", "?") for n in wf["nodes"]
                          for c in (n.get("credentials") or {}).values()
                          if isinstance(c, dict)})
    print("========== DRY-RUN ==========")
    print(f"Instância : {url}")
    print(f"Nome      : {wf['name']}")
    print(f"Nós       : {len(wf['nodes'])}")
    print(f"Gatilhos  : {', '.join(gatilhos) or 'nenhum identificado (confira!)'}")
    print(f"Credenciais referenciadas: {', '.join(credenciais) or 'nenhuma'}")
    print("O workflow será criado DESATIVADO.")
    print("=============================")

    if not confirmar():
        print("Cancelado. Nada foi criado.")
        return 1

    try:
        criado = api(url, key, "/workflows", corpo)
    except urllib.error.HTTPError as e:
        detalhe = e.read().decode()[:300]
        print(f"ERRO {e.code} ao criar. Resposta da API:\n{detalhe}")
        if e.code == 400:
            print("Erro 400 aponta problema no JSON do workflow; a mensagem acima diz o campo.")
        elif e.code in (401, 403):
            print("Problema de credencial no meio da operação. Gere outra API key e repita.")
        return 1
    except urllib.error.URLError as e:
        print(f"ERRO de conexão ao criar: {e.reason}. Nada foi confirmado; confira na interface.")
        return 1

    wf_id = criado.get("id")
    if not wf_id:
        print("A API criou mas não devolveu id. Resposta recebida:")
        print(json.dumps(criado, ensure_ascii=False)[:300])
        print("Abra a interface do n8n e procure o workflow pelo nome.")
        return 1

    # Verificação pós-criação: existe e está inativo?
    try:
        conferido = api(url, key, f"/workflows/{wf_id}")
        ativo = conferido.get("active", False)
        nome = conferido.get("name")
    except (urllib.error.HTTPError, urllib.error.URLError):
        print(f"Workflow criado (id {wf_id}), mas a conferência falhou.")
        print(f"Abra e confira manualmente: {url}/workflow/{wf_id}")
        return 1

    print(f"\nCriado: {nome} (id {wf_id})")
    print(f"Ativo : {ativo} {'<- ERRO, revise já!' if ativo else '(correto, nasce desativado)'}")
    print(f"Abra e revise: {url}/workflow/{wf_id}")
    print("\nPróximos passos do aluno:")
    print("  1. Revisar nó a nó na interface.")
    print("  2. Conectar as credenciais no cofre do n8n (se ainda não existem).")
    print("  3. Executar manualmente com dado de teste próprio.")
    print("  4. Só então ativar.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
