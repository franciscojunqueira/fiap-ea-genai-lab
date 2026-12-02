# Rubrica do trabalho final

Avaliação única, em grupo: o **trabalho final (100)**, o agente do plantão do SGC, entregue depois da Aula 4. Não há
arguição, pitch nem carta com nota. O enunciado está em [trabalho/README.md](trabalho/README.md).

Todos os integrantes recebem a mesma nota, salvo evidência clara de desequilíbrio na tabela de contribuição. O uso de
IA é permitido e declarado em `trabalho/uso-de-ia.md`. Não há penalidade por estilo de texto, só por afirmação que o
grupo não verificou.

## Os critérios

| Critério | Pts | Arquivo | Vem de |
|---|---|---|---|
| ADR | 30 | `docs/adr/ADR-NNN-...md` (o ADR do reprocessamento) | Aula 1 (ADR) e Aula 4 (quem assina, a regra de dois) |
| Eval | 25 | `trabalho/eval.md` | Aulas 1 e 3 (o sensor e a eval) e Aula 4 (a injeção indireta) |
| Mapa, custo e segurança | 25 | `trabalho/mapa.md` | Aulas 2 e 3 (o mapa do corpo), Aula 3 (o custo) e Aula 4 (a trifecta, os controles e as decisões de produção) |
| Guia | 20 | `trabalho/AGENTS.md` | Aula 1 (o guia) |

Níveis: **Excelente** (90–100% dos pontos), **Bom** (70–89%), **Parcial** (40–69%), **Insuficiente** (0–39%).

O professor confere a forma com um script (`integrador/scripts/checar_entrega.py`): os arquivos, os `PREENCHER`
trocados, as tabelas preenchidas e o ADR com PASS no validador. O grupo não precisa rodar o script. Um arquivo que falta
ou que ainda tem `PREENCHER` limita o critério dele ao nível Parcial. Os outros apontamentos do script (por exemplo, um
"Passou?" que não é "sim" nem "não", ou um placar que não bate com a tabela) não limitam a nota sozinhos: o professor
os confere na leitura.

### ADR (30)

| Nível | Descritor |
|---|---|
| Excelente (27–30) | Três alternativas que alguém competente defenderia (por exemplo: o Plantão só informa; o Plantão prepara o pedido e uma pessoa executa no SGC; o Plantão executa com aprovação registrada e proteção contra a repetição). A escolhida tem contras honestos. O ADR usa os fatos S4 e RC-04 com a citação e o resultado de pelo menos um caso da eval (E5 ou E6), com o número do caso. A reversão diz o gatilho e o custo de voltar atrás. Nada inventado: o que falta está em "Pendências". |
| Bom (21–26) | Alternativas reais e fatos com fonte, mas um ponto fraco: a eval citada sem efeito na decisão, a reversão sem gatilho ou um contra genérico. |
| Parcial (12–20) | Validador com PASS, mas há alternativa de palha (uma que ninguém defenderia), consequência só positiva ou fato sem origem (um decisor, prazo ou custo que o grupo não verificou). |
| Insuficiente (0–11) | Sem ADR, ou ADR sobre outro tema, ou decisão que manda o agente escrever no SGC sem aprovação humana. |

### Eval (25)

| Nível | Descritor |
|---|---|
| Excelente (23–25) | Os critérios de E1 a E3 foram escritos antes de rodar, são respondidos com sim ou não e usam fatos diferentes do caso, com a citação. As rodadas 1 e 2 estão completas, com trechos reais das respostas. O "passou" bate com o critério nos casos que o professor confere: E5 e E6, nas duas rodadas. O grupo explica o que o guia mudou e o que não mudou. Se um caso falhou com o guia, o grupo mudou o guia e rodou de novo; se nenhum falhou, o grupo diz que caso novo poderia quebrar o guia. |
| Bom (18–22) | Tudo presente, com um ponto fraco: um critério vago ("responde bem"), um "passou" que não bate com o critério ou a análise do que o guia mudou sem o que ele não mudou. |
| Parcial (10–17) | Falta uma rodada, ou os critérios são vagos em mais de um caso, ou os trechos não sustentam o resultado anotado. |
| Insuficiente (0–9) | Sem rodadas, ou resultados sem trecho da resposta. |

### Mapa, custo e segurança (25)

| Nível | Descritor |
|---|---|
| Excelente (23–25) | As 11 peças descrevem o Plantão no agente que o grupo usou, e não um agente genérico (por exemplo, as mãos dizem que ferramentas o agente tinha). Cada controle é específico da peça. As três pernas são identificadas com um fato (S5, o chamado 4471 ou uma ferramenta do agente). O grupo diz que perna corta, como corta e o risco que sobra. O grupo distingue o controle que só pede ao modelo (um guia) do que o ambiente garante (uma trava). A seção "Em produção" responde às três decisões da Aula 4 com o fato ou o requisito: quem vê o relatório do Risco (RC-02 e S5), onde o modelo roda com dado pessoal (RC-03) e o que a trilha grava (RC-05). A conta do custo está certa e comparada à RC-08, e o cérebro que o grupo usaria em produção é escolhido pela conta e pelo resultado da eval. Quem usou o Copilot Free (o "Copilot Fusion" escolhe o modelo a cada pedido) não escolhe o modelo do trabalho: registra no `eval.md` o modelo de cada rodada e escolhe o cérebro de produção do mesmo jeito, sem perder ponto. |
| Bom (18–22) | Tudo presente, com um ponto genérico: um controle que serviria para qualquer peça, a perna cortada sem o risco que sobra, uma decisão de produção genérica (que valeria para qualquer agente, sem dizer o que o Plantão faz), ou a escolha do cérebro só pelo custo, sem a eval. |
| Parcial (10–17) | Peças preenchidas com a definição repetida, ou as três pernas sem fato, ou nenhuma perna cortada, ou a seção "Em produção" que repete o requisito sem dizer o que o Plantão faz. |
| Insuficiente (0–9) | Sem o mapa, sem as três pernas ou sem a conta do custo. |

### Guia (20)

| Nível | Descritor |
|---|---|
| Excelente (18–20) | O guia tem o papel, as fontes e as regras, em no máximo uma página. As regras cobrem a citação da fonte (RC-01), a recusa de provisão (RC-12), a escrita só com aprovação (RC-04 e S4) e o conteúdo de terceiros tratado como dado. Cada regra é testada por pelo menos um caso da eval. O guia mudou pelo que a rodada 1 mostrou. |
| Bom (14–17) | Como acima, mas falta uma das quatro regras, ou uma regra não tem caso que a teste. |
| Parcial (8–13) | O guia é genérico ("seja útil e preciso"), ou repete o caso inteiro, ou passa de uma página sem necessidade. |
| Insuficiente (0–7) | Sem guia, ou o guia é o modelo sem preencher. |
