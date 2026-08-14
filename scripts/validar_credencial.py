#!/usr/bin/env python3
"""Valida a conexao com a instancia n8n do aluno antes de qualquer operacao.

Uso:
    python3 validar_credencial.py

Le as variaveis de ambiente:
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
        print("Sem instancia ainda? Siga references/setup-n8n.md")
        return 1

    req = urllib.request.Request(
        f"{url}/api/v1/workflows?limit=1",
        headers={"X-N8N-API-KEY": key, "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            if resp.status != 200:
                print(f"ERRO: a instancia respondeu HTTP {resp.status}.")
                return 1
            data = json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        if e.code == 401:
            print("ERRO 401: API key invalida ou expirada. Gere outra em Settings > n8n API.")
        else:
            print(f"ERRO HTTP {e.code}: {e.reason}")
        return 1
    except urllib.error.URLError as e:
        print(f"ERRO de conexao: {e.reason}")
        print("Confira se a N8N_URL esta certa e se a instancia esta no ar.")
        return 1
    except json.JSONDecodeError:
        print("ERRO: a URL respondeu, mas nao com a API do n8n.")
        print("Confira se a N8N_URL aponta pra raiz da instancia (sem /api no final).")
        return 1

    total = len(data.get("data", []))
    print(f"OK: conectado a {url}")
    print(f"OK: API key valida (workflows visiveis: {'1 ou mais' if total else '0'})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
