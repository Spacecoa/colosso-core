# COLOSSO Core

Núcleo compartilhado dos projetos do ecossistema COLOSSO (Leia por Mim,
Radar Municipal e futuros eixos). Biblioteca Python — instalar e importar,
sem duplicar infraestrutura.

## Filosofia

- **Uma stack, muitos eixos**: LLM local, WhatsApp, auditoria e documentos
  são infraestrutura comum — cada projeto traz só sua lógica de domínio.
- **Open source e soberano**: AGPL-3.0, modelos open weights, zero API paga.
- **LGPD por desenho**: números hashados, dados mínimos, retenção curta.
- **Degradação segura**: tudo falha de forma explícita, nunca silenciosa.

## Módulos

| Módulo | Função |
|---|---|
| `colosso_core.llm` | Cliente Ollama: JSON estrito, retentativa, injetável para testes |
| `colosso_core.whatsapp` | Evolution API: enviar texto, salvar mídia base64, normalizar eventos |
| `colosso_core.auditoria` | Log de eventos em Postgres (hash LGPD, multi-app) |
| `colosso_core.documentos` | Geração de DOCX (minutas, pedidos LAI) |

## Instalar

```bash
pip install git+https://github.com/Spacecoa/colosso-core.git
# ou em desenvolvimento:
pip install -e .
```

## Usar

```python
from colosso_core import llm, whatsapp, auditoria

dados = llm.gerar_json("Extraia o valor deste trecho: ...")
whatsapp.enviar_texto("5511...@s.whatsapp.net", "Olá!")
auditoria.registrar(app="meu-app", numero="5511...", acao="explicado")
```

## Testes

```bash
python tests/test_core.py   # tudo mockado, sem serviços externos
```
