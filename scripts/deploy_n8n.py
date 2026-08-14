#!/usr/bin/env python3
"""Cria um workflow na instancia n8n do aluno, SEMPRE desativado.

Uso:
    python3 deploy_n8n.py caminho/do/workflow.json

O JSON deve conter: name, nodes, connections (formato de workflow do n8n).
O script:
  1. Valida as credenciais (mesma checagem do validar_credencial.py).
  2. Mostra o resumo do que vai criar e pede confirmacao digitada.
  3. Cria via POST /api/v1/workflows, sem ativar.
  4. Confere por GET que o workflow existe e esta inativo, e imprime o link.

A ativacao e SEMPRE manual, na interface, depois de revisar. Isso e regra
do metodo, nao limitacao tecnica: automacao que envia mensagem nunca deve
nascer ligada.
"""
import json
import os
import sys
import urllib.error
import urllib.request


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


def main() -> int:
    if len(sys.argv) != 2:
        print("Uso: python3 deploy_n8n.py caminho/do/workflow.json")
        return 1

    url = os.environ.get("N8N_URL", "").strip().rstrip("/")
    key = os.environ.get("N8N_API_KEY", "").strip()
    if not url or not key:
        print("N8N_URL e N8N_API_KEY precisam estar no ambiente.")
        print("Rode antes: python3 validar_credencial.py")
        return 1

    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            wf = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"Nao consegui ler o JSON do workflow: {e}")
        return 1

    faltando = [c for c in ("name", "nodes", "connections") if c not in wf]
    if faltando:
        print(f"JSON incompleto, faltam os campos: {', '.join(faltando)}")
        return 1

    # A API de criacao aceita apenas estes campos.
    corpo = {
        "name": wf["name"],
        "nodes": wf["nodes"],
        "connections": wf["connections"],
        "settings": wf.get("settings", {}),
    }

    # Dry-run: resumo do que sera criado.
    gatilhos = [n["name"] for n in wf["nodes"] if "trigger" in n.get("type", "").lower()
                or "webhook" in n.get("type", "").lower()]
    credenciais = sorted({c.get("name", "?") for n in wf["nodes"]
                          for c in (n.get("credentials") or {}).values()})
    print("========== DRY-RUN ==========")
    print(f"Instancia : {url}")
    print(f"Nome      : {wf['name']}")
    print(f"Nos       : {len(wf['nodes'])}")
    print(f"Gatilhos  : {', '.join(gatilhos) or 'nenhum identificado (confira!)'}")
    print(f"Credenciais referenciadas: {', '.join(credenciais) or 'nenhuma'}")
    print("O workflow sera criado DESATIVADO.")
    print("=============================")
    resposta = input("Digite CRIAR para confirmar: ").strip()
    if resposta != "CRIAR":
        print("Cancelado. Nada foi criado.")
        return 0

    try:
        criado = api(url, key, "/workflows", corpo)
    except urllib.error.HTTPError as e:
        detalhe = e.read().decode()[:300]
        print(f"ERRO {e.code} ao criar. Resposta da API:\n{detalhe}")
        print("Leia a mensagem acima: ela aponta o campo problematico do JSON.")
        return 1

    wf_id = criado.get("id")
    # Verificacao pos-criacao: existe e esta inativo?
    conferido = api(url, key, f"/workflows/{wf_id}")
    ativo = conferido.get("active", False)

    print(f"\nCriado: {conferido.get('name')} (id {wf_id})")
    print(f"Ativo : {ativo} {'<- ERRO, revise ja!' if ativo else '(correto, nasce desativado)'}")
    print(f"Abra e revise: {url}/workflow/{wf_id}")
    print("\nProximos passos do aluno:")
    print("  1. Revisar no a no na interface.")
    print("  2. Conectar as credenciais no cofre do n8n (se ainda nao existem).")
    print("  3. Executar manualmente com dado de teste proprio.")
    print("  4. So entao ativar.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
