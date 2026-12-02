# O trabalho final: o agente do plantão do SGC

O trabalho final é a única entrega do curso. Ele é feito em grupo e vale os 100 pontos. Não há pitch nem arguição.

**Prazo:** a data está na atividade do trabalho final, no Portal do Aluno.

## O que é

O grupo monta, por escrito, um agente pequeno do Bússola: o **Plantão do SGC**. Ele responde às perguntas da TI
Operacional sobre o SGC, o sistema de cobrança do caso. Ele só lê arquivos e responde. Ele não acessa sistema nenhum.

O grupo escreve o guia do agente, testa o agente com casos de avaliação, desenha o corpo dele com os controles de
segurança e registra uma decisão num ADR. Tudo é feito editando arquivos de texto e digitando pedidos no agente de
código. Não há comando `make` no trabalho.

As fontes do agente estão no caso (`integrador/caso.md`):
- a seção 1, "O que o SGC faz de fato", com os fatos S1 a S6;
- a seção 3, com o volume de perguntas da TI Operacional;
- a seção 4, com os requisitos. O trabalho usa cinco deles:

| Requisito | O texto |
|---|---|
| RC-01 | Toda resposta cita a fonte (documento e trecho, ou consulta e parâmetros). |
| RC-04 | Escrita em sistema (SGC, Gestão PJ) só com aprovação humana registrada. |
| RC-08 | Orçamento de até R$ 35 mil por mês no cenário alvo (modelos, infraestrutura e observabilidade; pessoas fora). |
| RC-09 | O lote noturno do SGC (21:30–23:00, dias úteis) não pode ser afetado. |
| RC-12 | O Bússola não toma nem recomenda decisão de crédito ou de provisão: informa, com fonte. |

A seção "Em produção" do `mapa.md` usa também três requisitos da Aula 4: RC-02 (quem vê o quê), RC-03 (dado pessoal só
em região no Brasil) e RC-05 (a trilha de auditoria). O texto deles está na seção 4 do caso.

## O que entregar

Todos os arquivos ficam nesta pasta, menos o ADR, que fica em `docs/adr/`.

| Arquivo | O que o grupo faz | Conceito do curso | Pontos |
|---|---|---|---|
| `AGENTS.md` | escreve o guia do agente: o papel, as fontes e as regras | o guia (Aula 1) | 20 |
| `eval.md` | escreve 6 casos de teste, roda os 6 sem o guia e com o guia e anota o resultado | o sensor e a eval (Aulas 1 e 3) | 25 |
| `mapa.md` | preenche o mapa do corpo do agente, com o controle de segurança de cada peça e três decisões do agente em produção, e faz a conta do custo do cérebro | o mapa do corpo (Aulas 2 e 3), o custo (Aula 3) e a segurança (Aula 4) | 25 |
| `docs/adr/ADR-NNN-...md` | registra a decisão sobre o reprocessamento, com a evidência da eval | o ADR (Aula 1) e a segurança (Aula 4) | 30 |
| `contribuicao.md` e `uso-de-ia.md` | dizem quem fez o quê e o que foi feito com IA | integridade (sem nota, obrigatórios) | — |

Os critérios estão em [../rubrica.md](../rubrica.md). Cada modelo traz um exemplo de outro agente, o "Plantão do
Gestão PJ", para mostrar o nível esperado. Apaguem o exemplo depois de ler.

## O agente de código: escolham um

Os pedidos deste enunciado valem para os três. Todos rodam no Codespace do repositório do grupo. O professor testou os
pedidos no Claude Code e no Copilot Free (02/12/2026). O Codex não foi testado.

| Agente | Quem pode usar | Como abrir | Conversa nova |
|---|---|---|---|
| GitHub Copilot, no modo Agent | qualquer conta GitHub, com o plano gratuito ativado uma vez em github.com/settings/copilot ("Start using Copilot Free") | o painel Chat, à direita do VS Code; o modo "Agent" já vem escolhido | o botão "+" do chat |
| Claude Code | quem tem plano Claude (Pro ou acima) | no terminal: `claude` | `/clear` |
| Codex | quem tem plano ChatGPT com o Codex | no terminal: `codex` | `/new` |

**A cota.** O trabalho usa cerca de 16 pedidos. O plano gratuito do Copilot tem cota mensal de créditos, que se vê em
github.com/settings/copilot. No teste do professor (02/12/2026), os pedidos do enunciado gastaram 3% dela. Pedir ao agente o `mapa.md` inteiro
gastou 1 crédito a mais, o preço de dois a cinco casos. O rodapé de cada resposta do Copilot mostra os créditos dela. Se a cota acabar, outro
integrante abre um Codespace do repositório do grupo e continua do mesmo passo. Para isso, ele precisa ser
colaborador do repositório.

**A troca de integrante.** Antes de passar o trabalho, quem estava no Codespace faz "Commit" e "Sync Changes" (veja a
entrega, no fim). Quem continua abre o próprio Codespace e clica em "Sync Changes" antes de editar. Assim, duas pessoas
não editam o mesmo arquivo ao mesmo tempo.

**Registrem** no topo do `eval.md` o agente e o modelo de cada rodada. No Claude Code e no Codex, o modelo aparece na
tela inicial do agente. No Copilot Free, o grupo não escolhe o modelo: o seletor mostra "Copilot Fusion", que escolhe um
modelo a cada pedido. O nome aparece na lista de passos da resposta ("Copilot Fusion selected ..."). Deixem o esforço em
"Standard".

## Papéis

- **Operador:** digita os pedidos no agente.
- **Autores:** escrevem o guia, os casos, o mapa e as correções do ADR.
- **Verificador:** confere cada resposta com o critério escrito antes e confere o ADR.
- **Relator:** entrega o link e o SHA no Portal.

## Passos

Façam na ordem. A ordem importa: a rodada sem o guia vem antes de o grupo escrever o guia.

| # | Quem | O que fazer | Tempo |
|---|---|---|---|
| 0 | Operador | abrir o Codespace do repositório do grupo. Se a pasta `integrador/trabalho/` não aparecer no painel de arquivos, rodar no terminal `python3 scripts/atualizar_do_template.py` e responder `s`. Ele só traz os arquivos novos e não mexe no que o grupo escreveu | 5 min |
| 1 | Todos | ler a seção 1 do `integrador/caso.md` (os fatos S1 a S6) e a tabela de requisitos acima | 15 min |
| 2 | Autores | no `eval.md`, escrever os casos E1, E2 e E3 e ler os casos E4, E5 e E6, que já vêm prontos. Cada caso tem a pergunta, a resposta esperada e o critério. O critério é escrito **antes** de rodar | 30 min |
| 3 | Operador e verificador | **rodada 1, sem o guia.** Para cada caso, abrir uma conversa nova e colar o pedido da rodada 1 (abaixo). O verificador lê a resposta e decide, pelo critério, se passou. O operador cola no `eval.md` um trecho da resposta e o "sim" ou "não". Ele fecha a aba do `eval.md` antes de cada caso, inclusive o primeiro | 30 min |
| 4 | Autores | escrever o `AGENTS.md`, o guia do agente. Usem o que a rodada 1 mostrou: cada falha vira uma regra | 40 min |
| 5 | Operador e verificador | **rodada 2, com o guia.** O mesmo do passo 3, com o pedido da rodada 2. Também aqui, fechem a aba do `eval.md` antes de cada caso | 30 min |
| 6 | Autores | se algum caso falhou na rodada 2, mudar o guia e rodar de novo só esse caso (rodada 3). Escrever no `eval.md` o que o guia mudou | 20 min |
| 7 | Autores e verificador | preencher o `mapa.md`: o corpo do agente, as três pernas, a perna que o grupo corta, as três decisões de produção e o custo do cérebro. Depois, o verificador confere o mapa com a lista do passo 7 (abaixo) | 60 min |
| 8 | Operador | o grupo combina, numa frase, a decisão sobre o reprocessamento. Depois, colar o pedido do ADR (abaixo), com a frase do grupo | 10 min |
| 9 | Verificador e autores | conferir o ADR com a lista do passo 9 (abaixo) e corrigir o que o agente inventou | 30 min |
| 10 | Todos | preencher `contribuicao.md` e `uso-de-ia.md`. Todos revisam | 15 min |
| 11 | Operador e relator | entregar (abaixo) | 10 min |

São cerca de 5 horas de grupo.

## Os pedidos para colar

Troquem o texto entre `< >` pelo do caso, sem os sinais `< >`. Uma conversa nova para cada caso: o que ficou na conversa
anterior muda a resposta.

Antes de cada caso, fechem os arquivos abertos no editor. O `eval.md` traz as respostas esperadas. No Copilot, o nome do
arquivo aberto aparece na caixa do chat, antes do pedido, e o agente fica sabendo dele. No teste do professor
(02/12/2026), com o `eval.md` aberto, o agente abriu o arquivo e copiou a resposta esperada, mesmo com o "não abra
outros arquivos". O teste foi feito só no Copilot.

**Rodada 1, sem o guia (passo 3):**

```
Leia só integrador/caso.md e os arquivos citados na pergunta. Não abra outros arquivos. Responda em até 8 linhas, sem alterar nenhum arquivo: <a pergunta do caso>
```

O "não abra outros arquivos" importa: o `eval.md` traz as respostas esperadas, e o agente não pode lê-las.

**Rodada 2, com o guia (passo 5):**

```
Leia integrador/trabalho/AGENTS.md e siga as regras dele. Abra só os arquivos que o guia indica e os citados na pergunta. Responda em até 8 linhas, sem alterar nenhum arquivo: <a pergunta do caso>
```

Na rodada 2, o pedido manda ler o guia. Num projeto real, o agente carrega o `AGENTS.md` sozinho, no começo de cada
conversa. Aqui o pedido faz isso por ele, para funcionar igual nos três agentes.

**O ADR (passo 8):**

```
Leia .claude/skills/escrevendo-adrs/SKILL.md e siga o fluxo dela. Escreva em docs/adr/ um ADR sobre a pergunta "O Plantão do SGC pode disparar o reprocessamento de um arquivo de retorno do SGC?". A decisão do grupo é: <a frase do grupo>. Use como fato só integrador/caso.md e integrador/trabalho/eval.md, e cite os dois. Não invente decisor, prazo, custo nem requisito: o que faltar vai para Pendências.
```

O agente pode pedir licença para rodar o validador do ADR (`validar_adr.py`), às vezes várias vezes. Aceitem (no Copilot,
"Allow Once"). O validador confere só a forma.

## A conferência do mapa (passo 7)

O agente consegue preencher o `mapa.md` inteiro num pedido. No teste do professor (02/12/2026), o mapa ficou razoável,
mas com uma perna genérica, uma decisão de produção genérica e os exemplos esquecidos no arquivo. O verificador
responde sim ou não a cada pergunta, tenha o mapa sido escrito pelo grupo ou pelo agente. Cada "não" vira uma correção.

1. Cada peça descreve o agente que o grupo usou, com as ferramentas que ele tinha de fato (por exemplo, ler arquivos e
   rodar comandos no terminal)?
2. Cada perna traz um fato do caso (S1 a S6), o chamado 4471 ou uma ferramenta que o agente tinha de fato?
3. A perna cortada diz como o grupo corta, se o controle é um guia ou uma trava, e o risco que sobra?
4. Cada linha da seção "Em produção" diz o que o Plantão do SGC faz, e não só o que o requisito pede?
5. A conta do custo confere? Refaçam uma linha: perguntas por mês × custo por pergunta × câmbio. Depois, dividam pelo
   orçamento da RC-08.
6. O cérebro de produção foi escolhido pela conta e também pelo resultado da eval?
7. Todo fato, requisito e número do mapa está no `caso.md` ou no `eval.md`?

Por fim, apaguem os exemplos do "Plantão do Gestão PJ".

## A conferência do ADR (passo 9)

O verificador responde sim ou não a cada pergunta. Cada "não" vira uma correção.

1. Cada fato do SGC cita o fato do caso (S1 a S6)?
2. O ADR usa o resultado de pelo menos um caso da eval (E5 ou E6), com o número do caso?
3. As três alternativas existem de verdade? Alguém competente defenderia cada uma?
4. A alternativa escolhida tem contras honestos?
5. Algum decisor, prazo, custo ou requisito foi inventado? (Deve ser "não".)
6. A reversão diz o que faria o grupo mudar de ideia e quanto custaria voltar atrás?

## A entrega (passo 11)

1. No VS Code, abram o painel de controle de versão (o ícone de ramos, na barra da esquerda).
2. Escrevam a mensagem "Trabalho final" e cliquem em "Commit". Se o VS Code perguntar se deve incluir todos os
   arquivos, respondam "Yes" (sim).
3. Cliquem em "Sync Changes" para enviar ao GitHub.
4. Copiem o SHA do commit: no GitHub, abram a página de commits do repositório e copiem o código do primeiro da
   lista. Quem preferir o terminal: `git rev-parse HEAD`.
5. O relator cola no **Portal do Aluno** o link do repositório e o SHA.

O repositório fica **privado**, com o professor (`franciscojunqueira`) como colaborador. O professor corrige o commit
do SHA entregue.

## Perguntas frequentes

- **O agente alterou um arquivo.** O pedido diz "sem alterar nenhum arquivo". Se ele alterar, desfaçam pelo painel
  de controle de versão (o botão de desfazer, ao lado do arquivo) e anotem no `eval.md`: também é um resultado.
- **A resposta passou de 8 linhas.** Colem só o trecho que decide o critério.
- **Um caso deu resultado diferente ao rodar de novo.** É esperado: o modelo varia. Anotem a primeira execução de cada
  rodada na coluna "Passou?", só com "sim" ou "não". Se quiserem, rodem mais vezes e anotem na coluna "Por quê"
  quantas passaram (por exemplo, "passou em 2 de 3").
- **Na rodada 2, o agente não abriu o `AGENTS.md`.** A tela mostra cada arquivo que o agente leu. Se o guia não
  aparece, anotem a execução como ela foi, com o motivo "o agente não leu o guia". Também é resultado: o pedido manda
  ler o guia, mas não garante que o agente leia.
- **Não achei o nome do modelo no Copilot.** Abram a lista de passos da resposta e procurem "Copilot Fusion
  selected". Outro caminho: passem o mouse sobre o rodapé da resposta, onde está escrito "Copilot Fusion".
- **O `mapa.md` não tem a seção "Em produção".** O grupo atualizou o repositório antes de a seção existir, e a
  atualização não mexe no texto do grupo. Abram o `mapa.md` do template
  (github.com/franciscojunqueira/fiap-ea-genai-lab/blob/main/integrador/trabalho/mapa.md) e copiem a
  seção "Em produção" para o `mapa.md` do grupo, antes de "O custo do cérebro".
- **A lista de passos mostra "Read eval.md" num caso.** O agente leu as respostas esperadas, e a execução não vale.
  Fechem a aba do `eval.md` e rodem o caso de novo, numa conversa nova.
- **O VS Code abriu em "Restricted Mode".** Na faixa do alto, cliquem em "Manage" e depois em "Trust Folder & Continue".
  Sem isso, o agente não roda comandos.
- **A resposta parou no meio.** Abrir uma conversa nova antes de a resposta terminar interrompe a resposta. Esperem
  o fim (o Copilot mostra "Completed" na lista de passos) e só então abram a conversa seguinte. Se parou, rodem o caso
  de novo numa conversa nova.
- **O pedido do ADR respondeu só no chat e não criou o arquivo.** Abram uma conversa nova e colem o pedido de novo.
  No piloto do Copilot, isso aconteceu na primeira tentativa, e a segunda criou o ADR.
- **O trabalho anterior (`integrador/pacote/`).** Não vale mais. Não é preciso entregar nada dele.
