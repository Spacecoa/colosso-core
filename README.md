# COLOSSO Core

![Licença: AGPL-3.0](https://img.shields.io/badge/licen%C3%A7a-AGPL--3.0-blue)
![Python](https://img.shields.io/badge/python-3.11%2B-green)

> 🧭 **Ecossistema COLOSSO** — projeto **0** (a fundação)
> **Core** › [Leia por Mim](https://github.com/Spacecoa/leia-por-mim) › [Radar Municipal](https://github.com/Spacecoa/radar-municipal) › [Trabalho Justo](https://github.com/Spacecoa/trabalho-justo)

**O que é:** a caixa de ferramentas comum dos projetos COLOSSO. Em vez de cada
projeto reinventar a roda, as peças que todos usam moram aqui:

| Peça | Para que serve |
|---|---|
| `llm` | Falar com a IA local (Ollama) — respostas em JSON confiável |
| `whatsapp` | Mandar e receber mensagens (Evolution API) |
| `auditoria` | Registrar o que aconteceu, sem guardar dado pessoal — telefone em HMAC, consentimento explícito e direitos do titular (MEUS DADOS / APAGAR) prontos |
| `documentos` | Gerar arquivos Word (recursos, pedidos de informação) |

Guia de privacidade e LGPD de todo o ecossistema: [docs/PRIVACIDADE.md](docs/PRIVACIDADE.md)

**Para quem é:** quem quer criar um novo bot de utilidade pública sem começar
do zero. Código aberto (AGPL-3.0).

## Instalar

```bash
pip install git+https://github.com/Spacecoa/colosso-core.git
```

## Exemplo mínimo

```python
from colosso_core import llm, whatsapp, auditoria

# Perguntar algo à IA e receber JSON confiável
resposta = llm.gerar_json("Responda {'ok': true} em JSON")

# Mandar mensagem no WhatsApp
whatsapp.enviar_texto("5511999999999@s.whatsapp.net", "Olá!")

# Registrar um atendimento (o telefone vira um código irreconhecível)
auditoria.registrar(app="meu-projeto", numero="5511999999999", acao="atendido")

# Privacidade: consentimento e direitos do titular (LGPD, art. 18)
auditoria.consentir(app="meu-projeto", numero="5511999999999")
auditoria.tem_consentimento(app="meu-projeto", numero="5511999999999")  # True
auditoria.consultar_titular(app="meu-projeto", numero="5511999999999")  # MEUS DADOS
auditoria.apagar_titular(app="meu-projeto", numero="5511999999999")     # APAGAR
```

## Testar

```bash
python tests/test_core.py   # não precisa de nenhum serviço rodando
```

## Projetos que usam este núcleo

- **Leia por Mim** — explica cartas do INSS
- **Radar Municipal** — vigia gastos de prefeituras
- **Trabalho Justo** — direitos de quem trabalha em app

Site do projeto: github.com/Spacecoa/colosso-site
