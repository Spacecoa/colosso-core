"""Geração de documentos DOCX (minutas, pedidos de LAI, ofícios).

Modelo deliberadamente simples: título + seções numeradas + campos em branco
para dados pessoais (LGPD: o cidadão preenche o mínimo, na máquina dele).
"""
from docx import Document


def gerar_docx(titulo: str, secoes: list[dict], saida: str,
               rodape: str | None = None) -> str:
    """Gera um DOCX estruturado.

    secoes: [{"titulo": str|None, "paragrafos": [str, ...]}, ...]
    Retorna o caminho do arquivo salvo.
    """
    doc = Document()
    doc.add_heading(titulo, level=1)
    for secao in secoes:
        if secao.get("titulo"):
            doc.add_heading(secao["titulo"], level=2)
        for p in secao.get("paragrafos", []):
            doc.add_paragraph(p)
    if rodape:
        doc.add_paragraph(f"\n{rodape}")
    doc.save(saida)
    return saida
