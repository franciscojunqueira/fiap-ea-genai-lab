#!/usr/bin/env python3
"""Confere a estrutura do trabalho final (o Plantão do SGC, em integrador/trabalho/). Executar (professor):

Uso: python3 integrador/scripts/checar_entrega.py final [raiz do repositório]

Confere só o que é determinístico: arquivos presentes, PREENCHER substituído, seções e tabelas
preenchidas, os casos E1 a E6 nas duas rodadas, as 11 peças do mapa e o ADR que cita a eval, com PASS no
validador e só requisitos RC-NN que existem no caso. O grupo não precisa rodar este script.
Se o conteúdo é bom, quem julga é a rubrica (integrador/rubrica.md).
"""
import re
import subprocess
import sys
from pathlib import Path

# Mínimos do trabalho final, definidos no enunciado (integrador/trabalho/README.md)
MIN_USO_IA = 3
MIN_INTEGRANTES = 4  # grupos de 4 a 5 (proposta, seção 3.2); quem saiu fica na tabela, com a data
CASOS = ("E1", "E2", "E3", "E4", "E5", "E6")
SECOES_GUIA = ["Papel", "Fontes", "Regras", "Conteúdo de terceiros", "Como responder"]
PECAS = ("O cérebro", "O ciclo", "As mãos", "A tomada (MCP)", "Quem assina", "As receitas", "O caderno",
         "A conferência", "Os ajudantes", "A portaria (AI gateway)", "As regras da casa")

REQUISITO_CASO = re.compile(r"\bRC-\d{2}\b")


def normalizar(texto):
    """'Não', 'nao', '**não**', 'Sim.' viram 'nao' ou 'sim'."""
    t = texto.strip().strip("*").strip().rstrip(".!").strip().lower()
    return t.replace("ã", "a")


def sem_comentarios(texto):
    return re.sub(r"<!--.*?-->", "", texto, flags=re.DOTALL)


def secoes(texto):
    """{título: corpo} pelos cabeçalhos '## '."""
    partes, atual = {}, None
    for linha in texto.splitlines():
        if linha.startswith("## "):
            atual = linha[3:].strip()
            partes[atual] = []
        elif linha.startswith("# "):
            atual = None
        elif atual is not None:
            partes[atual].append(linha)
    return {k: "\n".join(v).strip() for k, v in partes.items()}


def linhas_de_tabela(texto):
    """Linhas de dados de todas as tabelas do texto, sem os cabeçalhos (a linha antes de cada |---|)."""
    linhas = [l.strip() for l in texto.splitlines()]
    separador = re.compile(r"^\|[\s:|-]+\|$")
    dados = []
    for i, l in enumerate(linhas):
        if not l.startswith("|") or separador.match(l):
            continue
        if i + 1 < len(linhas) and separador.match(linhas[i + 1]):
            continue  # cabeçalho
        dados.append([c.strip() for c in l.strip("|").split("|")])
    return dados


class Conferencia:
    def __init__(self, raiz):
        self.raiz = raiz
        self.pasta = raiz / "integrador" / "trabalho"
        self.erros, self.avisos = [], []

    def ler(self, relativo):
        caminho = self.pasta / relativo
        if not caminho.is_file():
            self.erros.append(f"Falta integrador/trabalho/{relativo}. Recupere o modelo com `git checkout template/main -- integrador/trabalho/{relativo}`.")
            return None
        texto = sem_comentarios(caminho.read_text(encoding="utf-8"))
        if "PREENCHER" in texto:
            n = texto.count("PREENCHER")
            self.erros.append(f"integrador/trabalho/{relativo}: ainda há {n} 'PREENCHER'. Substitua pelo conteúdo do grupo.")
        return texto

    def secoes_cheias(self, relativo, texto, nomes):
        partes = secoes(texto)
        for nome in nomes:
            corpo = partes.get(nome)
            if corpo is None:
                self.erros.append(f"integrador/trabalho/{relativo}: falta a seção '## {nome}' do modelo.")
            elif not corpo.strip():
                self.erros.append(f"integrador/trabalho/{relativo}: a seção '## {nome}' está vazia.")
        return partes

    def tabela(self, relativo, texto, minimo, oque):
        linhas = [l for l in linhas_de_tabela(texto) if any(c for c in l)]
        if len(linhas) < minimo:
            self.erros.append(f"integrador/trabalho/{relativo}: {len(linhas)} {oque}; o mínimo é {minimo}.")
        return linhas

    def casos(self, relativo, linhas, coluna_passou=None):
        """Os casos E1 a E6, cada um com todas as colunas preenchidas e o 'Passou?' em sim ou não."""
        vistos = {l[0].strip() for l in linhas if l}
        for caso in CASOS:
            if caso not in vistos:
                self.erros.append(f"integrador/trabalho/{relativo}: falta a linha do caso {caso}.")
        for l in linhas:
            if l and l[0].strip() in CASOS:
                if any(not c.strip() for c in l):
                    self.erros.append(f"integrador/trabalho/{relativo}: a linha do caso {l[0].strip()} tem coluna vazia.")
                if coluna_passou is not None and len(l) > coluna_passou:
                    if normalizar(l[coluna_passou]) not in ("sim", "nao"):
                        self.erros.append(f"integrador/trabalho/{relativo}: no caso {l[0].strip()}, a coluna 'Passou?' "
                                          f"deve ser 'sim' ou 'não' (está '{l[coluna_passou].strip()}').")

    def guia(self):
        texto = self.ler("AGENTS.md")
        if texto is not None:
            self.secoes_cheias("AGENTS.md", texto, SECOES_GUIA)

    def eval(self):
        texto = self.ler("eval.md")
        if texto is None:
            return
        partes = self.secoes_cheias("eval.md", texto, ["Os casos", "Rodada 1: sem o guia", "Rodada 2: com o guia",
                                                        "O que o guia mudou"])
        self.casos("eval.md (Os casos)", linhas_de_tabela(partes.get("Os casos", "")))
        for rodada, titulo in (("1", "Rodada 1: sem o guia"), ("2", "Rodada 2: com o guia")):
            corpo = partes.get(titulo, "")
            linhas = linhas_de_tabela(corpo)
            self.casos(f"eval.md (Rodada {rodada})", linhas, coluna_passou=2)
            self.placar(rodada, corpo, linhas)

    def placar(self, rodada, corpo, linhas):
        """O placar anotado bate com o número de 'sim' da tabela? Só avisa: quem julga é o professor."""
        m = re.search(r"Placar da rodada \d:\*\*\s*(\d+)", corpo)
        if not m:
            return
        sims = sum(1 for l in linhas if l and l[0].strip() in CASOS and len(l) > 2 and normalizar(l[2]) == "sim")
        if int(m.group(1)) != sims:
            self.avisos.append(f"integrador/trabalho/eval.md: o placar da rodada {rodada} diz {m.group(1)}, "
                               f"mas a tabela tem {sims} 'sim'.")

    def mapa(self):
        texto = self.ler("mapa.md")
        if texto is None:
            return
        partes = self.secoes_cheias("mapa.md", texto, ["As peças", "As três pernas", "A perna que o grupo corta",
                                                        "Em produção", "O custo do cérebro"])
        pecas = [l for l in linhas_de_tabela(partes.get("As peças", "")) if l and l[0].strip() in PECAS]
        if len(pecas) < len(PECAS):
            self.erros.append(f"integrador/trabalho/mapa.md: {len(pecas)} de {len(PECAS)} peças na tabela. Recupere as linhas do modelo.")
        for l in pecas:
            if len(l) < 5 or any(not c.strip() for c in l[2:5]):
                self.erros.append(f"integrador/trabalho/mapa.md: a peça '{l[0].strip()}' tem coluna vazia.")
        self.tabela("mapa.md (As três pernas)", partes.get("As três pernas", ""), 3, "perna(s)")
        for l in self.tabela("mapa.md (Em produção)", partes.get("Em produção", ""), 3, "decisão(ões)"):
            if len(l) < 3 or any(not c.strip() for c in l[:3]):
                self.erros.append(f"integrador/trabalho/mapa.md: a decisão de produção '{l[0].strip()}' tem coluna vazia.")

    def adr(self):
        pasta = self.raiz / "docs" / "adr"
        adrs = [a for a in sorted(pasta.glob("ADR-*.md")) if "eval.md" in a.read_text(encoding="utf-8")]
        if not adrs:
            self.erros.append("docs/adr/: nenhum ADR cita integrador/trabalho/eval.md. O ADR do trabalho final usa o "
                              "resultado da eval (passo 8 do enunciado).")
            return
        caso = self.raiz / "integrador" / "caso.md"
        validos = set(REQUISITO_CASO.findall(caso.read_text(encoding="utf-8"))) if caso.is_file() else set()
        for adr in adrs:
            citados = set(REQUISITO_CASO.findall(adr.read_text(encoding="utf-8")))
            if not citados & validos:
                self.erros.append(f"docs/adr/{adr.name}: não cita nenhum requisito do caso (RC-01 a RC-12).")
            for rc in sorted(citados - validos):
                self.erros.append(f"docs/adr/{adr.name}: cita {rc}, que não existe em integrador/caso.md.")
        validador = self.raiz / ".agents" / "skills" / "escrevendo-adrs" / "scripts" / "validar_adr.py"
        r = subprocess.run([sys.executable, str(validador)] + [str(a) for a in adrs], capture_output=True, text=True)
        if r.returncode != 0:
            falhas = [l.strip() for l in r.stdout.splitlines() if l.startswith("[FAIL]") or l.strip().startswith("ERRO")]
            self.erros.append("ADR com FAIL no validador da skill escrevendo-adrs:\n    " + "\n    ".join(falhas))

    def final(self):
        self.guia()
        self.eval()
        self.mapa()
        self.adr()
        texto = self.ler("contribuicao.md")
        if texto is not None:
            self.tabela("contribuicao.md", texto, MIN_INTEGRANTES, "integrante(s) (se alguém saiu, mantenha a linha com a data)")
            if "- [x]" not in texto.lower():
                self.erros.append("integrador/trabalho/contribuicao.md: marque '- [x] Todos os integrantes leram e concordam com esta tabela.'")
        texto = self.ler("uso-de-ia.md")
        if texto is not None:
            self.tabela("uso-de-ia.md", texto, MIN_USO_IA, "registro(s) de uso de IA")


def main(argv):
    if len(argv) < 2 or argv[1] != "final":
        print(__doc__)
        return 2
    raiz = Path(argv[2]).resolve() if len(argv) > 2 else Path(__file__).resolve().parent.parent.parent
    c = Conferencia(raiz)
    c.final()
    for e in c.erros:
        print(f"  ERRO  {e}")
    for a in c.avisos:
        print(f"  AVISO {a}")
    if c.erros:
        print(f"FAIL (trabalho final): {len(c.erros)} erro(s). Corrija e rode de novo.")
        return 1
    print("PASS (trabalho final): estrutura completa. O conteúdo é avaliado pela rubrica (integrador/rubrica.md).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
