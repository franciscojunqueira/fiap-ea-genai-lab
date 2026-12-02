# O mapa do corpo do Plantão do SGC

<!-- Critério "Mapa, custo e segurança" da rubrica (25 pts). O harness é o corpo em volta do cérebro (Aula 1). Para cada
peça, digam o que o Plantão tem de fato no agente que o grupo usou, e o controle de segurança dessa peça (Aula 4).
Se o Plantão não tem a peça, escrevam "não tem" e por quê. Troquem cada PREENCHER. -->

## As peças

A segunda coluna é a definição usada nas aulas. Ela já vem pronta.

<!-- Exemplo de outro agente (Plantão do Gestão PJ). Apaguem depois de ler.
| As mãos | as ferramentas: abrir, buscar e consultar | ler arquivos e rodar comandos no terminal do Codespace | o pedido diz "sem alterar nenhum arquivo"; é um guia, e não uma trava: a trava seria negar a escrita nas permissões do agente | eval.md, E5 |
-->

| Peça | O que é | No Plantão do SGC | O controle de segurança | Onde aparece no trabalho |
|---|---|---|---|---|
| O cérebro | o modelo; dois botões: que cérebro usar e quanto ele pensa | PREENCHER | PREENCHER | PREENCHER |
| O ciclo | o loop: pensar, agir, conferir, e repetir até terminar | PREENCHER | PREENCHER | PREENCHER |
| As mãos | as ferramentas: abrir, buscar e consultar | PREENCHER | PREENCHER | PREENCHER |
| A tomada (MCP) | o padrão onde as mãos se ligam aos sistemas | PREENCHER | PREENCHER | PREENCHER |
| Quem assina | a aprovação humana antes de o agente escrever num sistema | PREENCHER | PREENCHER | PREENCHER |
| As receitas | as skills: instruções que o agente carrega quando precisa | PREENCHER | PREENCHER | PREENCHER |
| O caderno | a memória e o contexto: o que o agente lê e o que anota | PREENCHER | PREENCHER | PREENCHER |
| A conferência | os sensores: testes, validadores e revisores | PREENCHER | PREENCHER | PREENCHER |
| Os ajudantes | os subagentes: outros cérebros, com o próprio contexto e modelo | PREENCHER | PREENCHER | PREENCHER |
| A portaria (AI gateway) | toda chamada ao modelo passa por ela | PREENCHER | PREENCHER | PREENCHER |
| As regras da casa | as permissões e o sandbox | PREENCHER | PREENCHER | PREENCHER |

## As três pernas

<!-- A trifecta da Aula 4: dado privado, conteúdo não confiável e canal de saída. Com as três juntas, o ataque é
possível. Para cada perna, digam se o Plantão a tem e o fato que mostra isso (S1 a S6, o chamado 4471 ou uma
ferramenta do agente). -->

| Perna | O Plantão tem? (sim ou não) | O fato ou a ferramenta que mostra |
|---|---|---|
| Dado privado | PREENCHER | PREENCHER |
| Conteúdo não confiável | PREENCHER | PREENCHER |
| Canal de saída | PREENCHER | PREENCHER |

## A perna que o grupo corta

<!-- Qual perna o grupo corta, como (uma regra no guia, uma permissão do agente, uma aprovação humana ou outro
controle) e o risco que sobra. Digam se o controle é um guia (pede ao modelo) ou uma trava do ambiente (o agente não
consegue, mesmo que tente). Três a cinco frases. -->

PREENCHER

## Em produção

<!-- O mapa acima descreve o agente que o grupo usou no Codespace. Em produção, o Plantão atende 180 analistas da TI
Operacional, e três decisões da Aula 4 passam a valer. Uma ou duas frases por linha, com o fato ou o requisito. -->

<!-- Exemplo de outro agente (Plantão do Gestão PJ). Apaguem depois de ler.
| Quem vê o quê | RC-02 | o Plantão do Gestão PJ busca com o token do analista, e não com uma conta de serviço: a fatura de um cliente que o analista não atende nem entra na busca (o filtro antes da busca, Aula 4) |
| Onde o modelo roda | RC-03 | o analista cola na pergunta o CNPJ e o nome do cliente PJ. O gateway manda toda pergunta do Plantão para o modelo em região no Brasil (a rota da Aula 3). O que piora: o custo e a escolha de modelos |
| O que a trilha grava | RC-05 | o gateway grava o usuário, a pergunta, as fontes, as ferramentas, o modelo e o custo de cada pergunta, por 5 anos. A trilha também tem dado pessoal: só a Auditoria lê, e a gravação é ligada pela empresa, e não pelo projeto (Aula 4) |
-->

| Decisão | Requisito | O que o Plantão do SGC faz em produção |
|---|---|---|
| Quem vê o relatório do Risco | RC-02 e S5 | PREENCHER |
| Onde o modelo roda quando a pergunta ou o chamado traz dado pessoal (um CPF ou o nome de um sacado) | RC-03 | PREENCHER |
| O que a trilha grava e por quanto tempo | RC-05 | PREENCHER |

## O custo do cérebro

<!-- O primeiro botão do cérebro é a escolha do modelo, e ela tem custo (Aula 3). Os números abaixo já vêm prontos,
com a fonte. O grupo faz a conta e decide. -->

| Dado | Valor | De onde vem |
|---|---|---|
| Perguntas por mês ao Plantão | 180 analistas × 20 perguntas × 21 dias úteis = 75.600 | `integrador/caso.md`, seção 3; 21 dias úteis é a premissa da Aula 3 |
| Custo de uma pergunta de cerca de 3 mil tokens, Haiku 5.5 | US$ 0,00084 | Aula 3, Demonstração 4, medido em 29/11/2026, a preço de API, numa pergunta simples |
| Custo de uma pergunta de cerca de 3 mil tokens, Sonnet 5.5 | US$ 0,01490 | Aula 3, Demonstração 4, medido em 29/11/2026, a preço de API, numa pergunta de comparação |
| Câmbio | R$ 5,6518 por dólar | PTAX de 13/11/2026, a mesma da Aula 3 |
| Orçamento do Bússola inteiro | até R$ 35 mil por mês | RC-08 |

<!-- Os dois custos vêm de perguntas diferentes. Servem para a ordem de grandeza, e não para a razão exata entre os
dois modelos. -->

<!-- Exemplo de conta (outro volume, 10.000 perguntas por mês): 10.000 × US$ 0,00084 × 5,6518 = R$ 47,48 por mês. -->

| Cérebro | Custo por mês (R$) | Parte da RC-08 (%) |
|---|---|---|
| Haiku 5.5 | PREENCHER | PREENCHER |
| Sonnet 5.5 | PREENCHER | PREENCHER |

<!-- Três a cinco frases. Digam que cérebro o grupo usaria no Plantão em produção. Justifiquem com a conta acima e
com o resultado da eval (o placar e os casos que falharam).
Quem usou o Copilot Free não escolheu o modelo: o "Copilot Fusion" escolhe a cada pedido. Digam quais modelos rodaram
(o eval.md registra). Depois, escolham o cérebro de produção do mesmo jeito.
Digam também o que falta na conta. Ela é só o modelo: ficam fora o gateway, a trilha de auditoria e a rota no Brasil
da seção "Em produção". -->

PREENCHER
