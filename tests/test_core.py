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


def teste_auditoria():
    r = auditoria.registrar(app="teste", numero="5511999", acao="explicado",
                            meta={"tipo_decisao": "indeferimento"})
    assert r["numero_hash"] and r["numero_hash"] != "5511999"
    r2 = auditoria.registrar(app="teste", acao="coleta")  # evento sem usuário
    assert r2["numero_hash"] is None
    print("OK  auditoria: hash LGPD e evento sem usuário")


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
    teste_documentos()
    print("\nTodos os testes do core passaram.")
