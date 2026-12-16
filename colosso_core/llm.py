"""Cliente Ollama compartilhado: JSON estrito + retentativa.

Padrão do ecossistema: o LLM só estrutura o que está no contexto —
campos null onde a informação falta, nunca inventar.
"""
import json
import os
import re

import httpx

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
LLM_MODEL = os.getenv("LLM_MODEL", "qwen2.5:14b-instruct-q4_K_M")


def chamar(prompt: str, formato_json: bool = True, modelo: str | None = None,
           cliente=None, timeout: int = 180) -> str:
    """Chama o Ollama e retorna o texto da resposta. `cliente` injetável p/ testes."""
    cliente = cliente or httpx
    corpo = {"model": modelo or LLM_MODEL, "prompt": prompt, "stream": False}
    if formato_json:
        corpo["format"] = "json"
    r = cliente.post(f"{OLLAMA_URL}/api/generate", json=corpo, timeout=timeout)
    r.raise_for_status()
    return r.json()["response"]


def extrair_json(resposta: str) -> dict:
    """Parseia a resposta como JSON; isola o bloco entre chaves se necessário."""
    resposta = resposta.strip()
    try:
        return json.loads(resposta)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", resposta, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        raise ValueError(f"LLM não retornou JSON válido: {resposta[:200]}")


def gerar_json(prompt: str, tentativas: int = 2, **kw) -> dict:
    """Gera JSON validado, retentando em caso de resposta malformada."""
    ultimo_erro: Exception | None = None
    for _ in range(tentativas):
        try:
            return extrair_json(chamar(prompt, **kw))
        except (ValueError, httpx.HTTPError) as e:
            ultimo_erro = e
    raise RuntimeError(f"LLM falhou após {tentativas} tentativas: {ultimo_erro}")


def gerar_embedding(texto: str, modelo: str = "bge-m3", cliente=None) -> list[float]:
    cliente = cliente or httpx
    r = cliente.post(f"{OLLAMA_URL}/api/embed",
                     json={"model": modelo, "input": texto}, timeout=120)
    r.raise_for_status()
    return r.json()["embeddings"][0]
