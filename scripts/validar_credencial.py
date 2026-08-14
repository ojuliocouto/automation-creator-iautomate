#!/usr/bin/env python3
"""Valida a conexão com a instância n8n do aluno antes de qualquer operação.

Uso:
    python3 ~/.claude/skills/automation-creator-iautomate/scripts/validar_credencial.py

Lê as variáveis de ambiente:
    N8N_URL      ex: https://n8n.seudominio.com.br  (sem barra no final)
    N8N_API_KEY  gerada em Settings > n8n API > Create API key
"""
import json
import os
import sys
import urllib.error
import urllib.request


def main() -> int:
    url = os.environ.get("N8N_URL", "").strip().rstrip("/")
    key = os.environ.get("N8N_API_KEY", "").strip()

    if not url or not key:
        print("FALTA CONFIGURAR:")
        if not url:
            print('  export N8N_URL="https://sua-instancia.exemplo.com"')
        if not key:
            print('  export N8N_API_KEY="sua_api_key"')
        print("\nGere a API key em: Settings > n8n API > Create API key")
        print("Sem instância ainda? Siga references/setup-n8n.md")
        return 1

    req = urllib.request.Request(
        f"{url}/api/v1/workflows?limit=1",
        headers={"X-N8N-API-KEY": key, "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            if resp.status != 200:
                print(f"ERRO: a instância respondeu HTTP {resp.status}.")
                return 1
            data = json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        if e.code == 401:
            print("ERRO 401: API key inválida ou expirada. Gere outra em Settings > n8n API.")
            if ".app.n8n.cloud" in url:
                print("Se você está no trial do n8n Cloud: a API não é liberada no trial,")
                print("só a partir do plano Starter. Veja references/setup-n8n.md, seção 1.")
        else:
            print(f"ERRO HTTP {e.code}: {e.reason}")
        return 1
    except urllib.error.URLError as e:
        print(f"ERRO de conexão: {e.reason}")
        print("Confira se a N8N_URL está certa e se a instância está no ar.")
        return 1
    except json.JSONDecodeError:
        print("ERRO: a URL respondeu, mas não com a API do n8n.")
        print("Confira se a N8N_URL aponta pra raiz da instância (sem /api no final).")
        return 1

    total = len(data.get("data", []))
    print(f"OK: conectado a {url}")
    print(f"OK: API key válida (workflows visíveis: {'1 ou mais' if total else '0'})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
