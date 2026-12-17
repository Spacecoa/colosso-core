"""Auditoria compartilhada em Postgres — uma tabela, vários apps.

LGPD por desenho:
- número do usuário gravado como HMAC-SHA256 (chave em AUDIT_HMAC_KEY), nunca
  em claro. SHA-256 puro seria reversível por força bruta, porque telefone tem
  poucas combinações possíveis; o HMAC com chave secreta inviabiliza isso;
- conteúdo de documentos nunca é armazenado — só metadados do evento;
- consentimento explícito (art. 11, I, para dados sensíveis) fica em tabela
  própria (`consentimentos`);
- direitos do titular (art. 18): `consultar_titular` e `apagar_titular`
  sustentam os comandos "MEUS DADOS" e "APAGAR" dos bots.

ATENÇÃO (produção): defina AUDIT_HMAC_KEY no .env com um valor longo e secreto.
Se trocar a chave, os hashes antigos deixam de casar — planeje a migração.
Sem banco disponível: `registrar` não persiste (nunca derruba o atendimento),
mas `tem_consentimento` retorna False (fail-closed: sem registro de
consentimento, dado sensível não é processado).
"""
import hashlib
import hmac
import os
from datetime import datetime, timezone

DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/colosso")
AUDIT_HMAC_KEY = os.getenv("AUDIT_HMAC_KEY", "troque-me-em-producao")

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

DDL_CONSENTIMENTOS = """
CREATE TABLE IF NOT EXISTS consentimentos (
    app TEXT NOT NULL,
    numero_hash CHAR(64) NOT NULL,
    ts TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (app, numero_hash)
);
"""


def hash_numero(numero: str, chave: str | None = None) -> str:
    """Pseudonimização do telefone: HMAC-SHA256 com chave secreta."""
    chave = AUDIT_HMAC_KEY if chave is None else chave
    return hmac.new(chave.encode(), numero.encode(), hashlib.sha256).hexdigest()


def _executar(sql: str, params: tuple = (), conexao=None, fetch: bool = False):
    """Executa SQL; `conexao` injetável para testes (não é fechada aqui)."""
    if conexao is not None:
        cur = conexao.execute(sql, params)
        return cur.fetchall() if fetch else cur
    import psycopg
    with psycopg.connect(DATABASE_URL) as conn:
        cur = conn.execute(sql, params)
        return cur.fetchall() if fetch else cur


def registrar(app: str, acao: str, tipo: str = "evento", numero: str | None = None,
              meta: dict | None = None, conexao=None) -> dict:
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
        _executar(DDL, (), conexao)
        try:
            from psycopg.types.json import Jsonb
            meta_sql = Jsonb(registro["meta"])
        except ImportError:
            import json
            meta_sql = json.dumps(registro["meta"])
        _executar(
            "INSERT INTO eventos (app, ts, numero_hash, tipo, acao, meta)"
            " VALUES (%s, %s, %s, %s, %s, %s)",
            (registro["app"], registro["ts"], registro["numero_hash"],
             registro["tipo"], registro["acao"], meta_sql), conexao)
    except Exception:
        pass  # fallback: não bloquear o usuário por falha de log
    return registro


def consentir(app: str, numero: str, conexao=None) -> bool:
    """Grava o consentimento explícito do titular. False se sem banco."""
    try:
        _executar(DDL_CONSENTIMENTOS, (), conexao)
        _executar(
            "INSERT INTO consentimentos (app, numero_hash, ts) VALUES (%s, %s, %s)"
            " ON CONFLICT (app, numero_hash) DO NOTHING",
            (app, hash_numero(numero), datetime.now(timezone.utc).isoformat()),
            conexao)
        return True
    except Exception:
        return False


def tem_consentimento(app: str, numero: str, conexao=None) -> bool:
    """Verifica consentimento. FAIL-CLOSED: sem banco, retorna False —
    dado sensível não é processado sem comprovação."""
    try:
        linhas = _executar(
            "SELECT 1 FROM consentimentos WHERE app = %s AND numero_hash = %s",
            (app, hash_numero(numero)), conexao, fetch=True)
        return bool(linhas)
    except Exception:
        return False


def consultar_titular(app: str, numero: str, conexao=None) -> list[dict]:
    """Direito de acesso (art. 18, I e II): o que guardamos sobre este número."""
    try:
        linhas = _executar(
            "SELECT ts, tipo, acao FROM eventos"
            " WHERE app = %s AND numero_hash = %s ORDER BY ts",
            (app, hash_numero(numero)), conexao, fetch=True)
        return [{"ts": str(l[0]), "tipo": l[1], "acao": l[2]} for l in linhas]
    except Exception:
        return []


def apagar_titular(app: str, numero: str, conexao=None) -> int:
    """Direito de eliminação (art. 18, VI): apaga eventos E consentimento.
    Retorna quantos registros de evento foram apagados (0 também em falha)."""
    h = hash_numero(numero)
    try:
        cur = _executar(
            "DELETE FROM eventos WHERE app = %s AND numero_hash = %s",
            (app, h), conexao)
        _executar(
            "DELETE FROM consentimentos WHERE app = %s AND numero_hash = %s",
            (app, h), conexao)
        return getattr(cur, "rowcount", 0) or 0
    except Exception:
        return 0
