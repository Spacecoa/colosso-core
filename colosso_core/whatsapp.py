"""Cliente Evolution API (WhatsApp) compartilhado."""
import base64
import os

import httpx

EVOLUTION_URL = os.getenv("EVOLUTION_URL", "http://localhost:8080")
EVOLUTION_API_KEY = os.getenv("EVOLUTION_API_KEY", "")


def enviar_texto(numero: str, texto: str, instancia: str | None = None,
                 cliente=None) -> dict:
    """Envia texto para um número (formato 5511...@s.whatsapp.net)."""
    cliente = cliente or httpx
    instancia = instancia or os.getenv("EVOLUTION_INSTANCE", "colosso")
    r = cliente.post(
        f"{EVOLUTION_URL}/message/sendText/{instancia}",
        json={"number": numero, "text": texto},
        headers={"apikey": EVOLUTION_API_KEY},
        timeout=30,
    )
    r.raise_for_status()
    return r.json()


def salvar_midia_base64(b64: str, destino: str) -> str:
    """Salva mídia recebida em base64. LGPD: apagar após o processamento."""
    with open(destino, "wb") as f:
        f.write(base64.b64decode(b64))
    return destino


def extrair_mensagem(evento: dict) -> dict | None:
    """Normaliza o evento messages.upsert da Evolution API.

    Retorna {numero, texto, imagem_b64, pdf_b64, audio_b64} ou None se o
    evento não for mensagem recebida de terceiro (ignora as próprias).
    """
    if evento.get("event") != "messages.upsert":
        return None
    dados = evento.get("data", {})
    chave = dados.get("key", {})
    if chave.get("fromMe"):
        return None
    msg = dados.get("message", {})
    return {
        "numero": chave.get("remoteJid", ""),
        "texto": msg.get("conversation")
                 or msg.get("extendedTextMessage", {}).get("text"),
        "imagem_b64": msg.get("imageMessage", {}).get("base64"),
        "pdf_b64": msg.get("documentMessage", {}).get("base64"),
        "audio_b64": msg.get("audioMessage", {}).get("base64"),
    }
