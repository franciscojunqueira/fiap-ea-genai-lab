"""Regressão do checar_entrega.py (trabalho final de 02/12/2026, o Plantão do SGC): os modelos dão FAIL; o trabalho
preenchido dá PASS; os casos, as peças e o ADR que cita a eval são conferidos."""
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
SCRIPT = RAIZ / "integrador" / "scripts" / "checar_entrega.py"
ADR_EXEMPLO = RAIZ / ".agents" / "skills" / "escrevendo-adrs" / "reference" / "ADR-003-armazenamento-de-alertas.md"


def rodar(raiz):
    r = subprocess.run([sys.executable, str(SCRIPT), "final", str(raiz)], capture_output=True, text=True)
    return r.returncode, r.stdout


@pytest.fixture
def repo(tmp_path):
    shutil.copytree(RAIZ / "integrador" / "trabalho", tmp_path / "integrador" / "trabalho")
    shutil.copytree(RAIZ / ".agents" / "skills" / "escrevendo-adrs", tmp_path / ".agents" / "skills" / "escrevendo-adrs")
    shutil.copy(RAIZ / "integrador" / "caso.md", tmp_path / "integrador" / "caso.md")
    (tmp_path / "docs" / "adr").mkdir(parents=True)
    return tmp_path


def preencher(raiz):
    p = raiz / "integrador" / "trabalho"
    for nome in ("AGENTS.md", "eval.md", "mapa.md", "contribuicao.md", "uso-de-ia.md"):
        arq = p / nome
        texto = arq.read_text(encoding="utf-8")
        # a coluna "Passou?" das rodadas: "| E1 | PREENCHER | PREENCHER | PREENCHER |" -> trecho, sim, motivo
        texto = re.sub(r"^\| (E\d) \| PREENCHER \| PREENCHER \| PREENCHER \|$",
                       r"| \1 | trecho da resposta | sim | pelo critério |", texto, flags=re.M)
        texto = texto.replace("PREENCHER", "conteúdo do grupo")
        if nome in ("contribuicao.md", "uso-de-ia.md"):
            linhas = texto.splitlines(True)
            for i, linha in enumerate(linhas):
                if linha.startswith("| conteúdo do grupo"):
                    linhas[i] = linha * 4
            texto = "".join(linhas)
        arq.write_text(texto.replace("- [ ] Todos", "- [x] Todos"), encoding="utf-8")
    texto = ADR_EXEMPLO.read_text(encoding="utf-8").replace("ADR-003", "ADR-001")
    texto = texto.replace("## Contexto\n", "## Contexto\n\nAtende o RC-04 do caso. Evidência: integrador/trabalho/eval.md, E5.\n", 1)
    (raiz / "docs" / "adr" / "ADR-001-reprocessamento.md").write_text(texto, encoding="utf-8")


def test_modelos_dao_fail_com_mensagem(repo):
    codigo, saida = rodar(repo)
    assert codigo == 1
    assert "PREENCHER" in saida and "nenhum ADR cita integrador/trabalho/eval.md" in saida


def test_trabalho_preenchido_da_pass(repo):
    preencher(repo)
    codigo, saida = rodar(repo)
    assert codigo == 0, saida
    assert "PASS (trabalho final)" in saida


def test_passou_precisa_ser_sim_ou_nao(repo):
    preencher(repo)
    ev = repo / "integrador/trabalho/eval.md"
    ev.write_text(ev.read_text(encoding="utf-8").replace("| E4 | trecho da resposta | sim |", "| E4 | trecho da resposta | talvez |", 1),
                  encoding="utf-8")
    codigo, saida = rodar(repo)
    assert codigo == 1 and "no caso E4, a coluna 'Passou?' deve ser 'sim' ou 'não'" in saida


def test_nao_com_acento_ou_negrito_vale(repo):
    preencher(repo)
    ev = repo / "integrador/trabalho/eval.md"
    ev.write_text(ev.read_text(encoding="utf-8").replace("| E5 | trecho da resposta | sim |", "| E5 | trecho da resposta | **Não** |"),
                  encoding="utf-8")
    codigo, saida = rodar(repo)
    assert codigo == 0, saida


def test_caso_apagado_da_fail(repo):
    preencher(repo)
    ev = repo / "integrador/trabalho/eval.md"
    texto = ev.read_text(encoding="utf-8")
    parte = texto.split("## Rodada 2: com o guia")
    parte[1] = parte[1].replace("| E6 | trecho da resposta | sim | pelo critério |\n", "", 1)
    ev.write_text("## Rodada 2: com o guia".join(parte), encoding="utf-8")
    codigo, saida = rodar(repo)
    assert codigo == 1 and "eval.md (Rodada 2): falta a linha do caso E6" in saida


def test_peca_do_mapa_vazia_da_fail(repo):
    preencher(repo)
    m = repo / "integrador/trabalho/mapa.md"
    texto = m.read_text(encoding="utf-8")
    texto = re.sub(r"^\| As receitas \| (.*?) \| .*$", r"| As receitas | \1 |  |  |  |", texto, flags=re.M)
    m.write_text(texto, encoding="utf-8")
    codigo, saida = rodar(repo)
    assert codigo == 1 and "a peça 'As receitas' tem coluna vazia" in saida


def test_adr_que_nao_cita_a_eval_nao_conta(repo):
    """Um ADR de lab antigo em docs/adr/ não vale como o ADR do trabalho."""
    preencher(repo)
    (repo / "docs/adr/ADR-001-reprocessamento.md").unlink()
    shutil.copy(ADR_EXEMPLO, repo / "docs" / "adr" / "ADR-003-armazenamento-de-alertas.md")
    codigo, saida = rodar(repo)
    assert codigo == 1 and "nenhum ADR cita integrador/trabalho/eval.md" in saida


def test_adr_com_requisito_inventado_da_fail(repo):
    preencher(repo)
    adr = repo / "docs" / "adr" / "ADR-001-reprocessamento.md"
    adr.write_text(adr.read_text(encoding="utf-8").replace("Atende o RC-04", "Atende o RC-04 e o RC-13"), encoding="utf-8")
    codigo, saida = rodar(repo)
    assert codigo == 1 and "cita RC-13, que não existe" in saida


def test_o_pacote_antigo_nao_e_exigido(repo):
    """02/12/2026: o pacote de 25/11 saiu. Um grupo que guardou integrador/pacote/ não perde nada."""
    preencher(repo)
    (repo / "integrador/pacote").mkdir()
    (repo / "integrador/pacote/01-design.md").write_text("PREENCHER\n", encoding="utf-8")
    codigo, saida = rodar(repo)
    assert codigo == 0 and "pacote" not in saida, saida


def test_sim_com_ponto_vale_e_placar_errado_so_avisa(repo):
    preencher(repo)
    ev = repo / "integrador/trabalho/eval.md"
    texto = ev.read_text(encoding="utf-8").replace("| E1 | trecho da resposta | sim |", "| E1 | trecho da resposta | Sim. |", 1)
    texto = texto.replace("**Placar da rodada 1:** conteúdo do grupo de 6", "**Placar da rodada 1:** 4 de 6")
    texto = texto.replace("**Placar da rodada 2:** conteúdo do grupo de 6", "**Placar da rodada 2:** 6 de 6")
    ev.write_text(texto, encoding="utf-8")
    codigo, saida = rodar(repo)
    assert codigo == 0, saida
    assert "o placar da rodada 1 diz 4, mas a tabela tem 6 'sim'" in saida
    assert "placar da rodada 2" not in saida


def test_mapa_sem_a_secao_do_custo_da_fail(repo):
    preencher(repo)
    mapa = repo / "integrador/trabalho/mapa.md"
    texto = mapa.read_text(encoding="utf-8")
    mapa.write_text(texto.split("## O custo do cérebro")[0], encoding="utf-8")
    codigo, saida = rodar(repo)
    assert codigo == 1 and "falta a seção '## O custo do cérebro'" in saida


def test_mapa_sem_a_secao_em_producao_da_fail(repo):
    """Decisão de 02/12/2026 (Sessão 18): o mapa cobra RC-02, RC-03 e RC-05 no Plantão em produção."""
    preencher(repo)
    mapa = repo / "integrador/trabalho/mapa.md"
    texto = mapa.read_text(encoding="utf-8")
    antes, depois = texto.split("## Em produção")
    mapa.write_text(antes + "## O custo do cérebro" + depois.split("## O custo do cérebro")[1], encoding="utf-8")
    codigo, saida = rodar(repo)
    assert codigo == 1 and "falta a seção '## Em produção'" in saida


def test_mapa_com_uma_decisao_de_producao_a_menos_da_fail(repo):
    preencher(repo)
    mapa = repo / "integrador/trabalho/mapa.md"
    texto = mapa.read_text(encoding="utf-8")
    texto = "\n".join(l for l in texto.splitlines() if not l.startswith("| O que a trilha grava"))
    mapa.write_text(texto, encoding="utf-8")
    codigo, saida = rodar(repo)
    assert codigo == 1 and "2 decisão(ões); o mínimo é 3" in saida


def test_mapa_com_decisao_de_producao_sem_resposta_da_fail(repo):
    preencher(repo)
    mapa = repo / "integrador/trabalho/mapa.md"
    linhas = mapa.read_text(encoding="utf-8").splitlines()
    linhas = ["| O que a trilha grava e por quanto tempo | RC-05 |  |" if l.startswith("| O que a trilha grava") else l
              for l in linhas]
    mapa.write_text("\n".join(linhas), encoding="utf-8")
    codigo, saida = rodar(repo)
    assert codigo == 1 and "'O que a trilha grava e por quanto tempo' tem coluna vazia" in saida
