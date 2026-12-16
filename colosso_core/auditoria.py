"""Auditoria compartilhada em Postgres — uma tabela, vários apps.

LGPD: número do usuário gravado como hash SHA-256, nunca em claro;
conteúdo de documentos nunca é armazenado — só metadados do evento.
"""
import hashlib
import os
from datetime import datetime, timezone

DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/colosso")

DDL = """
CREATE TABLE IF NOT EXISTS eventos (
    id SERIAL PRIMARY KEY,
    app TEXT NOT NULL,                   -- leia-por-mim | radar-municipal | ...
    ts TIMESTAMPTZ NOT NULL,
    numero_hash CHAR(64),                -- null em eventos sem usuário (coletas)
    tipo TEXT NOT NULL,                  -- texto | imagem | pdf | audio | coleta | ...
    acao TEXT NOT NULL,                  -- saudacao | explicado | revisao_humana | ...
    meta JSONB                           -- dados específicos do app (sem PII)
);
CREATE INDEX IF NOT EXISTS idx_eventos_app_ts ON eventos (app, ts);
"""


def hash_numero(numero: str) -> str:
    return hashlib.sha256(numero.encode()).hexdigest()


def registrar(app: str, acao: str, tipo: str = "evento", numero: str | None = None,
              meta: dict | None = None) -> dict:
    """Registra um evento. Sem banco disponível, retorna o registro sem persistir
    (auditoria nunca derruba o atendimento)."""
    registro = {
        "app": app,
        "ts": datetime.now(timezone.utc).isoformat(),
        "numero_hash": hash_numero(numero) if numero else None,
        "tipo": tipo,
        "acao": acao,
        "meta": meta or {},
    }
    try:
        import psycopg
        from psycopg.types.json import Jsonb
    except ImportError:
        return registro
    try:
        with psycopg.connect(DATABASE_URL) as conn:
            conn.execute(DDL)
            conn.execute(
                "INSERT INTO eventos (app, ts, numero_hash, tipo, acao, meta)"
                " VALUES (%s, %s, %s, %s, %s, %s)",
                (registro["app"], registro["ts"], registro["numero_hash"],
                 registro["tipo"], registro["acao"], Jsonb(registro["meta"])),
            )
    except Exception:
        pass  # fallback: não bloquear o usuário por falha de log
    return registro
