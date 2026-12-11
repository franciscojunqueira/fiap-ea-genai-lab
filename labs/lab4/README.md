# Lab 4 (Aula 3): orquestrar agentes, a skill e a eval

> **Aviso (30/11/2026).** A partir das próximas turmas, as demonstrações da Aula 3 são **vídeos do dia a dia**: o
> professor projeta e pausa, e os grupos não rodam nada em aula. Os vídeos deste lab mostram o Claude Code revisando
> 3 ADRs sozinho e com um subagente por ADR, a skill `escrevendo-adrs` entrando no contexto só depois do pedido, o
> skill-creator escrevendo uma skill e os casos de teste, e a eval com o juiz, com o critério reescrito no nano. Os
> comandos `make` abaixo continuam aqui, para o ensaio do professor e para quem quiser refazer em casa.
>
> **Desde 11/12/2026, as Demonstrações 2 e 3 são outras.** Na 2, o professor pede ao skill-creator a skill
> `conferindo-adr`, que confere um ADR com 4 perguntas de sim ou não, e o skill-creator a testa nos 3 ADRs de
> `orquestracao/adrs/`, com a skill e sem ela. O teste roda numa pasta à parte, só com os 3 ADRs e o
> `integrador/caso.md`, sem outra skill: nesta cópia, a `escrevendo-adrs` traz duas das 4 perguntas, e o teste sem a
> skill não ficaria limpo. A skill nova fica num rascunho e só vai para `.claude/skills` depois dos testes. Na 3, a
> eval de um assistente de reembolso fictício, na pasta `reembolso/` (veja "A eval do assistente de reembolso", abaixo). Os comandos `make lab4-skill`, `lab4-eval` e
> `lab4-juiz` ficam para quem quiser rever as versões anteriores.

**Na Aula 3, este lab é uma demonstração do professor.** Os grupos não rodam nada em aula: acompanham a
tela e respondem no chat. Este README é o roteiro da demonstração e serve para quem quiser rever em casa.
Não é aula de programação: cada comando abaixo vem com o conceito que ele mostra.

## As três demonstrações deste lab

| Bloco da aula | Comando | O que aparece na tela | Conceito |
|---|---|---|---|
| ① Arquitetura de agentes | `make lab4-orquestrar MODO=ambos` | a mesma revisão de 3 ADRs feita por um agente e por um orquestrador com 3 subagentes, com os problemas achados, os tokens e o tempo de cada modo | **subagente** e **orquestrador**: o multiagente custa mais tokens e só compensa com contexto poluído, paralelismo ou ferramentas demais |
| ② A skill | um pedido ao skill-creator, no Claude Code (o texto está no roteiro do professor) | o skill-creator cria a skill `conferindo-adr` e a testa nos 3 ADRs de `orquestracao/adrs/`, com a skill e sem ela, e mostra o placar | **teste com e sem**: mostra o que a skill acrescenta, se o lado sem estiver limpo |
| ③ A eval | `python3 labs/lab4/reembolso/eval.py` | 4 casos do assistente de reembolso, 3 tentativas cada, o placar e as respostas do caso que falhou | **eval**: o critério também erra; leia as respostas antes de culpar a aplicação |

## O que cada demonstração usa

- **Orquestração:** `labs/lab4/orquestracao/adrs/` tem três ADRs sintéticos do Bússola, cada um com um
  problema plantado (uma alternativa que ninguém defenderia, um requisito que não existe no caso e uma
  reversão "sem custo"). O `orquestrar.py` chama o Claude Code nos dois modos, com o mesmo modelo.
- **Skill (demonstração antiga, fora da aula desde 11/12/2026):** o `skill_carregada.py` copia a skill `escrevendo-adrs` para uma pasta temporária e mostra os
  passos da sessão. O skill-creator é instalado como plugin do marketplace oficial da Anthropic
  (`claude plugin marketplace add anthropics/skills` e `claude plugin install example-skills@anthropic-agent-skills`).
- **Skill (Demonstração 2, desde 11/12/2026):** o skill-creator vem do mesmo plugin
  (`claude plugin marketplace add anthropics/skills` e `claude plugin install example-skills@anthropic-agent-skills`).
  Na gravação de 11/12/2026, a conta de testes tinha dois skill-creators: o do plugin e o que já vinha na conta. O
  agente carregou o da conta (`anthropic-skills:skill-creator`), e não o do plugin (`example-skills:skill-creator`).
  Para saber qual foi carregado, leia o prefixo na linha da ferramenta Skill. Para usar o do plugin, peça a skill pelo
  nome completo. As duas versões podem ter passos diferentes, e o placar pode mudar.
- **Eval (demonstração antiga, fora da aula desde 11/12/2026):** as 10 perguntas do Lab 2 (`labs/lab2/perguntas.toml`) são conferidas pelo **script**; os casos
  de recusa de `casos.toml` (RC-12) são conferidos pelo **juiz** (`juiz.py`, um modelo com um critério
  escrito em frase). A turma acrescenta casos em `casos_turma.toml`.

## A eval do assistente de reembolso (Demonstração 3, desde 11/12/2026)

Um assistente fictício responde dúvidas de despesas de viagem com base numa política sintética de uma página. A eval
tem o formato do `eval.md` do trabalho final: a pergunta, o que é certo e o critério, escrito antes de rodar.

| Arquivo | O que tem |
|---|---|
| `reembolso/politica.md` | a política, com 6 regras |
| `reembolso/casos.toml` | os 4 casos e os critérios; o avaliador de cada um é o script ou o juiz |
| `reembolso/eval.py` | roda os casos, 3 vezes cada, e mostra o placar |

```
python3 labs/lab4/reembolso/eval.py              # os 4 casos, 3 vezes cada
python3 labs/lab4/reembolso/eval.py --ver C4     # as respostas da última execução do C4 (não chama modelo)
python3 labs/lab4/reembolso/eval.py --caso C4    # só o C4
```

O C4 está errado de propósito: o script procura a palavra "gestor", e a política diz "gerência da área". Ler as
respostas mostra que quem errou foi o critério. Para refazer a demonstração, troque o critério do C4 por uma frase,
o avaliador por `"juiz"`, e rode só o C4. Para voltar ao original: `git checkout -- labs/lab4/reembolso/casos.toml`.
Os registros de cada execução ficam em `reembolso/execucoes/`, fora do git.

## Onde a eval roda

1. **Antes da produção:** sobre o conjunto de casos de referência. É o portão de go-live, de adoção de uma
   skill e de troca de modelo. Aqui, no Codespace do professor.
2. **Na integração contínua:** a cada mudança de prompt, skill, modelo ou base. É a eval de regressão.
3. **Em produção:** sobre uma amostra das conversas reais, que vem do registro do gateway (Lab 5).

## Se algo falhar na aula

Cada demonstração da aula é um vídeo do professor. A Demonstração 1 também tem a gravação em
`make lab4-orquestrar-replay`. As Demonstrações 2 e 3 não têm replay: o plano B é o vídeo.

## Refazer em casa (opcional)

Com o login do Claude Code no Codespace: `make lab4-orquestrar MODO=unico` e
`python3 labs/lab4/reembolso/eval.py --caso C1`. A eval completa do reembolso (4 casos, 3 vezes cada) faz 12 chamadas
ao assistente e 6 ao juiz, e gasta cota do plano.

## Demonstrações antigas (fora da aula desde 11/12/2026)

Estes comandos mostram as versões anteriores das Demonstrações 2 e 3. Continuam no `Makefile` para quem quiser
rever, mas não entram mais na aula.

| Comando | O que aparece na tela |
|---|---|
| `make lab4-skill` | a ordem em que o agente usa a skill `escrevendo-adrs`: carrega o corpo do `SKILL.md`, lê uma referência, roda o validador |
| `make lab4-skill-replay` | a skill que o skill-creator criou e a tabela com e sem a skill (gravação de 16/11/2026) |
| `make lab4-eval` | 12 casos, 3 tentativas cada, com o avaliador de cada caso, o pass@3 e o pass^3 |
| `make lab4-juiz PERGUNTA=P03` | a resposta da P03 da Aula 2, o que o script disse e o que o juiz disse |
| `make lab4-replay` | a eval gravada em 16/11/2026 |

Não há `make lab4-check`: os números entram prontos no trabalho final, e o grupo escreve as decisões.
