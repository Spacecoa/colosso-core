"""Testes do núcleo, tudo mockado (sem Ollama/Postgres/WhatsApp).

Uso: python tests/test_core.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from colosso_core import llm, whatsapp, auditoria, documentos


class Resposta:
    def __init__(self, dados): self._dados = dados
    def raise_for_status(self): pass
    def json(self): return self._dados


class ClienteLLM:
    def post(self, url, json=None, **kw):
        if "/api/embed" in url:
            return Resposta({"embeddings": [[0.1, 0.2, 0.3]]})
        return Resposta({"response": '{"valor": 42}'})


def teste_llm():
    assert llm.gerar_json("qualquer", cliente=ClienteLLM())["valor"] == 42
    assert llm.gerar_embedding("texto", cliente=ClienteLLM()) == [0.1, 0.2, 0.3]
    assert llm.extrair_json('texto antes {"a": 1} texto depois') == {"a": 1}
    print("OK  llm: JSON estrito, embedding e extração de JSON sujo")


def teste_whatsapp():
    evento = {"event": "messages.upsert",
              "data": {"key": {"remoteJid": "5511@s.whatsapp.net", "fromMe": False},
                       "message": {"conversation": "oi"}}}
    msg = whatsapp.extrair_mensagem(evento)
    assert msg["numero"].startswith("5511") and msg["texto"] == "oi"
    evento["data"]["key"]["fromMe"] = True
    assert whatsapp.extrair_mensagem(evento) is None
    print("OK  whatsapp: normalização de evento e anti-loop")


class ConexaoFalsa:
    """Banco em memória para testar consentimento e direitos do titular."""

    def __init__(self):
        self.consentimentos = set()
        self.eventos = []

    def execute(self, sql, params=()):
        s = sql.upper()
        cur = type("Cur", (), {"rowcount": 0})()
        if "INSERT INTO CONSENTIMENTOS" in s:
            self.consentimentos.add(params[1])
        elif "SELECT 1 FROM CONSENTIMENTOS" in s:
            cur.fetchall = lambda: [(1,)] if params[1] in self.consentimentos else []
        elif "DELETE FROM CONSENTIMENTOS" in s:
            self.consentimentos.discard(params[1])
        elif "INSERT INTO EVENTOS" in s:
            self.eventos.append(params)
        elif "DELETE FROM EVENTOS" in s:
            antes = len(self.eventos)
            self.eventos = [e for e in self.eventos if e[2] != params[1]]
            cur.rowcount = antes - len(self.eventos)
        elif "FROM EVENTOS" in s:
            rows = [(e[1], e[3], e[4]) for e in self.eventos if e[2] == params[1]]
            cur.fetchall = lambda: rows
        else:
            cur.fetchall = lambda: []
        return cur


def teste_auditoria():
    r = auditoria.registrar(app="teste", numero="5511999", acao="explicado",
                            meta={"tipo_decisao": "indeferimento"})
    assert r["numero_hash"] and r["numero_hash"] != "5511999"
    r2 = auditoria.registrar(app="teste", acao="coleta")  # evento sem usuário
    assert r2["numero_hash"] is None
    # HMAC: mesma chave, mesmo hash; chave diferente, hash diferente
    h1 = auditoria.hash_numero("5511999", chave="a")
    assert h1 == auditoria.hash_numero("5511999", chave="a")
    assert h1 != auditoria.hash_numero("5511999", chave="b")
    print("OK  auditoria: hash HMAC determinístico e dependente da chave")


def teste_consentimento_e_direitos():
    cx = ConexaoFalsa()
    # fail-closed simulado: sem consentimento, não processa
    assert auditoria.tem_consentimento("app", "5511", conexao=cx) is False
    assert auditoria.consentir("app", "5511", conexao=cx) is True
    assert auditoria.tem_consentimento("app", "5511", conexao=cx) is True
    auditoria.registrar(app="app", numero="5511", acao="explicado", conexao=cx)
    dados = auditoria.consultar_titular("app", "5511", conexao=cx)
    assert len(dados) == 1 and dados[0]["acao"] == "explicado"
    n = auditoria.apagar_titular("app", "5511", conexao=cx)
    assert n == 1
    assert auditoria.consultar_titular("app", "5511", conexao=cx) == []
    assert auditoria.tem_consentimento("app", "5511", conexao=cx) is False
    print("OK  auditoria: consentimento, MEUS DADOS e APAGAR (art. 18)")


def teste_documentos():
    caminho = documentos.gerar_docx(
        "PEDIDO DE INFORMAÇÃO — LAI",
        [{"titulo": "Ao Município de Exemplo", "paragrafos": ["Solicito..."]},
         {"titulo": None, "paragrafos": ["Nome: ____________"]}],
        "/tmp/teste_core.docx",
        rodape="Gerado pelo COLOSSO Core")
    from docx import Document
    doc = Document(caminho)
    assert any("PEDIDO DE INFORMAÇÃO" in p.text for p in doc.paragraphs)
    print("OK  documentos: DOCX gerado e legível")


if __name__ == "__main__":
    teste_llm()
    teste_whatsapp()
    teste_auditoria()
    teste_consentimento_e_direitos()
    teste_documentos()
    print("\nTodos os testes do core passaram.")
