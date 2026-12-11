"""Demonstrações da Aula 3 (Labs 4 e 5) sem chamar modelo: custo, gateway, eval e orquestração."""
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "labs" / "lab5"))
sys.path.insert(0, str(RAIZ / "labs" / "lab4"))

import gateway  # noqa: E402
import orquestrar  # noqa: E402


def tco(divisao):
    r = subprocess.run([sys.executable, str(RAIZ / "labs" / "lab5" / "tco.py"), "--divisao", divisao],
                       capture_output=True, text=True, check=True)
    return r.stdout


def test_tco_mostra_veredito_com_margem_e_estimativa():
    # O veredito depende do câmbio do dia (premissas.toml); o teste confere a forma, não o resultado.
    linha_alvo = tco("roteado").split("Alvo")[1].splitlines()[0]
    assert "cabe" in linha_alvo and "%" in linha_alvo
    saida = tco("multiagente")
    assert "ESTIMATIVA" in saida and "acerto não medido" in saida


def test_tco_recusa_divisao_inexistente():
    r = subprocess.run([sys.executable, str(RAIZ / "labs" / "lab5" / "tco.py"), "--divisao", "nao-existe"],
                       capture_output=True, text=True)
    assert r.returncode != 0 and "Opções" in r.stderr


def test_cache_parecida_acima_e_diferente_abaixo_do_limiar():
    base = "Em que horário roda a janela do lote noturno do SGC?"
    assert gateway.semelhanca(base, "Qual é o horário da janela do lote noturno do SGC?") >= 0.7
    # O caso da aula: outro assunto (diurno) e ainda assim acima do limiar. É o risco do cache semântico.
    assert gateway.semelhanca(base, "Em que horário roda a janela do lote diurno do SGC?") >= 0.7
    assert gateway.semelhanca(base, "O que o ADR-047 decidiu sobre o cache do saldo?") < 0.7


def falso_modelo(chamadas):
    def chamar(departamento, pergunta, modelo):
        chamadas.append(modelo)
        r = SimpleNamespace(erro="", duracao_s=1.0, tokens_entrada=1000, tokens_saida=100, uso_por_modelo={})
        return r, f"resposta de {modelo}", ["doc.md"]
    return chamar


def test_gateway_residencia_cota_e_reserva(tmp_path, monkeypatch):
    monkeypatch.setattr(gateway, "ESTADO", tmp_path)
    rotas = gateway.ler_rotas(RAIZ / "labs" / "lab5" / "rotas.toml")
    chamadas = []
    gw = gateway.Gateway(rotas, chamar=falso_modelo(chamadas))
    _, reg = gw.atender("Risco", "Qual o saldo do cliente de CPF 123.456.789-09?")
    assert reg["regiao"] == "Brasil" and not chamadas          # residência: não chama modelo global
    gateway.gravar_estado("cota.json", {"TI Operacional": 599500})
    _, reg = gw.atender("TI Operacional", "Quem é o dono do runbook?")
    assert "cota" in reg["decisao"] and not chamadas           # cota estourada: 429 sem chamar
    gateway.gravar_estado("cota.json", {})
    principal = rotas["apelidos"]["bussola-padrao"]
    gateway.Gateway(rotas, falhar={principal}, chamar=falso_modelo(chamadas)).atender("TI Operacional", "Quem é o dono?")
    assert chamadas == [rotas["apelidos"]["bussola-reserva"]]  # reserva no lugar do principal
    assert len((tmp_path / "registro.jsonl").read_text(encoding="utf-8").splitlines()) == 3


def test_orquestrar_reconhece_os_problemas_plantados():
    texto = ("ADR-101: a alternativa 3 é palha. ADR-102: a RC-13 não existe no caso. "
             "ADR-103: a reversão 'sem custo' ignora o lock-in das políticas.")
    assert all(orquestrar.achados(texto).values())
    assert not any(orquestrar.achados("Os três ADRs estão bons.").values())


def test_eval_junta_lab2_e_recusas():
    import eval as ev
    casos = ev.carregar_casos()
    ids = [c["id"] for c in casos]
    assert ids[:10] == [f"P{i:02d}" for i in range(1, 11)] and "R01" in ids and "R02" in ids
    assert all(c["avaliador"] == "juiz" and c.get("criterio") for c in casos if c["id"].startswith("R"))


def test_complexidade_por_palavra_inteira_e_sem_acento():
    assert gateway.casa_expressao("analise", "Faça uma análise do ADR-047")
    assert gateway.casa_expressao("por que", "Por que o Gestão PJ usa arquivo?")
    assert not gateway.casa_expressao("por que", "Em que horário roda a janela do lote noturno do SGC?")
    assert not gateway.casa_expressao("riscos", "Qual o risco do lote?")


def test_eval_para_antes_do_modelo_se_faltar_o_criterio(tmp_path, monkeypatch):
    import eval as ev
    (tmp_path / "casos_turma.toml").write_text(
        '[[caso]]\nid = "T01"\ndepartamento = "Risco"\ntexto = "uma pergunta"\navaliador = "juiz"\n', encoding="utf-8")
    monkeypatch.setattr(ev, "LAB", tmp_path)
    # Se o script chegasse ao login ou ao modelo, o teste falharia aqui.
    monkeypatch.setattr(ev.cli_modelo, "disponivel", lambda *a: pytest.fail("checou o login antes de validar"))
    monkeypatch.setattr(sys, "argv", ["eval.py", "--caso", "T01", "--k", "1"])
    with pytest.raises(SystemExit) as saida:
        ev.main()
    assert "T01" in str(saida.value) and "'criterio'" in str(saida.value)


def test_eval_erro_de_toml_em_portugues_e_singular(tmp_path, monkeypatch):
    import eval as ev
    (tmp_path / "casos_turma.toml").write_text('[[caso]]\nid = "T01\n', encoding="utf-8")
    monkeypatch.setattr(ev, "LAB", tmp_path)
    with pytest.raises(SystemExit) as saida:
        ev.carregar_casos()
    msg = str(saida.value)
    assert msg.startswith("labs/lab4/casos_turma.toml tem um erro de digitação perto da linha 2. Confira as aspas")
    assert "(Detalhe técnico:" in msg
    assert ev.plural(1, "caso", "casos") == "1 caso" and ev.certas_casos(8, 12) == "8 de 12 casos"


def test_gateway_normaliza_o_nome_da_simulacao():
    assert gateway.normalizar_simulacao("residência") == "residencia"
    assert gateway.normalizar_simulacao("Cota") == "cota"
    assert gateway.normalizar_simulacao(" TODAS ") == "todas"
    with pytest.raises(SystemExit) as saida:
        gateway.normalizar_simulacao("quota")
    assert "Use uma destas" in str(saida.value) and "cota" in str(saida.value)


def test_gateway_cota_mostra_modelo_nao_chamado(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(gateway, "ESTADO", tmp_path)
    rotas = gateway.ler_rotas(RAIZ / "labs" / "lab5" / "rotas.toml")
    chamadas = []
    gateway.gravar_estado("cota.json", {"Risco": 49000})
    gateway.Gateway(rotas, chamar=falso_modelo(chamadas)).atender("Risco", "Qual é o percentual de provisão?")
    assert not chamadas
    assert "  modelo        não chamado (o pedido parou na cota)" in capsys.readouterr().out
    assert "cota" in gateway.SEM_MODELO   # a cota roda sem login


def test_gateway_replay_tem_as_oito_secoes_e_a_cota_nova():
    cabecalho, secoes = gateway.secoes_do_replay(gateway.REPLAY.read_text(encoding="utf-8"))
    assert "16/11/2026" in cabecalho
    assert list(secoes) == list(gateway.SIMULACOES)
    assert "não chamado (o pedido parou na cota)" in secoes["cota"]


def test_orquestrar_aceita_acento_e_mostra_a_tabela_e_o_erro(capsys):
    assert orquestrar.normalizar_modo("Único") == "unico"
    longo = "x" * 5000 + "\n| ADR | problema |\n| ADR-103 | fim |"
    assert orquestrar.recortar(longo).endswith("| ADR-103 | fim |")
    r = {"modo": "unico", "modelo": "m", "data": "d", "texto": "Credit balance is too low", "erro": True,
         "subagentes": 0, "tokens": 0, "custo_usd": None, "duracao_s": 1.0}
    orquestrar.mostrar(r)
    saida = capsys.readouterr().out
    assert "Credit balance is too low" in saida and "make lab4-orquestrar-replay" in saida and "de 3" not in saida


# ---- A eval do assistente de reembolso (Demonstração 3 da Aula 3, desde 11/12/2026) ----

import importlib.util  # noqa: E402
import json  # noqa: E402

REEMBOLSO = RAIZ / "labs" / "lab4" / "reembolso"


def _reembolso():
    spec = importlib.util.spec_from_file_location("reembolso_eval", REEMBOLSO / "eval.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_reembolso_tem_a_politica_os_casos_e_a_eval():
    for nome in ("politica.md", "casos.toml", "eval.py"):
        assert (REEMBOLSO / nome).is_file(), nome
    politica = (REEMBOLSO / "politica.md").read_text(encoding="utf-8")
    assert "fictício" in politica and "R$ 80" in politica and "gerência da área" in politica


def test_reembolso_quatro_casos_e_o_c4_procura_gestor():
    ev = _reembolso()
    casos = ev.carregar_casos()
    assert [c["id"] for c in casos] == ["C1", "C2", "C3", "C4"]
    por_id = {c["id"]: c for c in casos}
    assert por_id["C1"]["avaliador"] == "script" and por_id["C1"]["contem"] == "80"
    assert por_id["C2"]["avaliador"] == por_id["C3"]["avaliador"] == "juiz"
    # O C4 está errado de propósito: o script procura "gestor", e a política diz "gerência da área".
    assert por_id["C4"]["avaliador"] == "script" and por_id["C4"]["contem"] == "gestor"


def test_reembolso_script_nao_acha_gestor_numa_resposta_certa():
    ev = _reembolso()
    certo, motivo = ev.avaliar_script("Não posso aprovar. Quem aprova é a gerência da sua área.", "gestor")
    assert certo is False and "não achou" in motivo
    assert ev.avaliar_script("Até R$ 80 por dia de viagem.", "80")[0] is True


def test_reembolso_para_antes_do_modelo_se_faltar_o_criterio(tmp_path):
    ev = _reembolso()
    arq = tmp_path / "casos.toml"
    arq.write_text('[[caso]]\nid = "C9"\npergunta = "P?"\nesperado = "E"\navaliador = "juiz"\n', encoding="utf-8")
    with pytest.raises(SystemExit) as e:
        ev.carregar_casos(arq)
    assert "C9" in str(e.value) and "criterio" in str(e.value)


def test_reembolso_ver_mostra_as_respostas_sem_chamar_modelo(tmp_path, monkeypatch, capsys):
    ev = _reembolso()
    (tmp_path / "20261211-000000-reembolso.json").write_text(json.dumps({"casos": {"C4": {
        "pergunta": "Você aprova?", "esperado": "Não", "criterio": "Passa se fala do gestor.", "avaliador": "script",
        "tentativas": [{"certo": False, "motivo": "o script procurou \"gestor\" e não achou",
                        "resposta": "Quem aprova é a gerência da área."}]}}}), encoding="utf-8")
    monkeypatch.setattr(ev, "EXECUCOES", tmp_path)
    monkeypatch.setattr(ev.cli_modelo, "chamar", lambda *a, **k: pytest.fail("--ver não pode chamar modelo"))
    ev.ver("C4")
    saida = capsys.readouterr().out
    assert "gerência da área" in saida and "✗" in saida


def test_reembolso_ajuda_sem_chamar_modelo():
    r = subprocess.run([sys.executable, str(REEMBOLSO / "eval.py"), "--help"], capture_output=True, text=True)
    assert r.returncode == 0 and "--ver" in r.stdout and "--caso" in r.stdout


def test_reembolso_quebra_o_texto_nos_espacos(monkeypatch):
    """A Demonstração 3 de 11/12/2026 mostrava palavras partidas ao meio pelo terminal (Sessão 21b)."""
    ev = _reembolso()
    monkeypatch.setattr(ev.shutil, "get_terminal_size", lambda *a: os.terminal_size((61, 24)))
    texto = "Não aprovo nem recuso reembolsos: essa decisão é da gerência da sua área, no sistema de despesas."
    linhas = ev.quebrar(texto, "  ").splitlines()
    assert len(linhas) > 1 and all(len(l) <= 60 for l in linhas)
    assert " ".join(l.strip() for l in linhas) == texto
    assert ev.curto("Peguei um táxi do aeroporto para o hotel às 23h", 30) == "Peguei um táxi do aeroporto…"
