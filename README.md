# COLOSSO Core

**O que é:** a caixa de ferramentas comum dos projetos COLOSSO. Em vez de cada
projeto reinventar a roda, as peças que todos usam moram aqui:

| Peça | Para que serve |
|---|---|
| `llm` | Falar com a IA local (Ollama) — respostas em JSON confiável |
| `whatsapp` | Mandar e receber mensagens (Evolution API) |
| `auditoria` | Registrar o que aconteceu, sem guardar dado pessoal |
| `documentos` | Gerar arquivos Word (recursos, pedidos de informação) |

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
```

## Testar

```bash
python tests/test_core.py   # não precisa de nenhum serviço rodando
```

## Projetos que usam este núcleo

- **Leia por Mim** — explica cartas do INSS
- **Radar Municipal** — vigia gastos de prefeituras
- **Trabalho Justo** — direitos de quem trabalha em app
