# Privacidade e LGPD — COLOSSO Core

O Core é a caixa de ferramentas: ele não fala com o público diretamente, mas é
ele quem guarda (ou não guarda) os dados de todos os projetos. As decisões de
privacidade do ecossistema moram aqui.

## 1. Aviso de privacidade — modelo para qualquer bot novo

> Eu sou o [NOME DO BOT], mantido por [NOME DO COLETIVO]. Eu guardo o mínimo:
> seu telefone vira um código que não dá para reverter, e documentos são
> apagados depois de lidos. Responda MEUS DADOS para ver o que eu guardo, ou
> APAGAR para apagar tudo. Dúvidas: [E-MAIL DO COLETIVO].

## 2. O que o Core já resolve no código

| Proteção | Onde | Como |
|---|---|---|
| Telefone nunca em claro | `colosso_core/auditoria.py` | HMAC-SHA256 com chave secreta (`AUDIT_HMAC_KEY`) |
| Consentimento explícito | `consentir()` / `tem_consentimento()` | Tabela própria; sem banco, não processa (*fail-closed*) |
| Direito de acesso | `consultar_titular()` | Sustenta o comando MEUS DADOS |
| Direito de eliminação | `apagar_titular()` | Sustenta o comando APAGAR (apaga eventos **e** consentimento) |
| Auditoria sem conteúdo | `registrar()` | Só metadados do evento, nunca o documento |

## 3. Checklist LGPD para quem cria um bot novo com o Core

- [ ] Definiu `AUDIT_HMAC_KEY` longa e secreta (mesma chave em todos os bots
      que dividem o banco — ou chaves diferentes se forem bancos separados)
- [ ] O bot pede consentimento **antes** de processar documento com possível
      dado sensível (veja o fluxo no Leia por Mim)
- [ ] Os comandos MEUS DADOS e APAGAR existem e foram testados
- [ ] Mídia é apagada logo após o uso (nunca "guardar por precaução")
- [ ] Logs do servidor não gravam conteúdo de mensagens nem documentos
- [ ] IA local (Ollama): nenhum dado pessoal sai do servidor
- [ ] Aviso de privacidade escrito em linguagem simples
- [ ] E-mail do encarregado de dados divulgado

## 4. ROPA — modelo de uma página (preencher por projeto)

| Campo | Preencher |
|---|---|
| Quem responde (controlador) | |
| Contato do encarregado | |
| O que se coleta | |
| Dado sensível? | |
| Para quê | |
| Base legal | |
| Onde fica | |
| Compartilha? | |
| Quanto tempo | |
| Como protege | HMAC no telefone, consentimento explícito, mídia apagada |
| Direitos | MEUS DADOS e APAGAR no WhatsApp |
| Incidente | |

## Referência rápida da lei (Lei 13.709/2018)

- **Art. 7º e 11** — quando pode tratar dados (consentimento é a base dos bots)
- **Art. 18** — direitos que os comandos MEUS DADOS e APAGAR atendem
- **Art. 37** — este registro (ROPA)
- **Art. 46** — segurança (HMAC, tokens, HTTPS)
- **Art. 48** — aviso de incidente à ANPD e às pessoas
- **Resolução CD/ANPD nº 2/2022** — obrigações simplificadas para agentes de
  pequeno porte (coletivos pequenos)
