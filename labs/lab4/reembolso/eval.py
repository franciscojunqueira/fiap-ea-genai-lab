#!/usr/bin/env python3
"""A eval do assistente de reembolso (Aula 3, Demonstração 3).

Executar:
  python3 labs/lab4/reembolso/eval.py              roda os 4 casos, 3 vezes cada
  python3 labs/lab4/reembolso/eval.py --caso C4    roda só um caso
  python3 labs/lab4/reembolso/eval.py --ver C4     mostra as respostas da última execução de um caso (não chama modelo)

As quatro peças de uma eval, cada uma num arquivo que dá para abrir:
  1. os casos:     casos.toml (a pergunta, o que é certo e o critério, escrito antes de rodar)
  2. a aplicação:  o assistente de reembolso, um modelo pequeno que recebe a política (politica.md) e a pergunta
  3. o avaliador:  o SCRIPT (procura um texto exato) ou o JUIZ (um modelo que aplica o critério), caso a caso
  4. o resultado:  a tabela na tela e um .json em execucoes/

O assistente e o juiz rodam pela CLI do operador (`claude -p`), como nos outros labs.
"""
import argparse
import json
import shutil
import sys
import textwrap
import time
import tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
sys.path.insert(0, str(RAIZ / "scripts"))
sys.path.insert(0, str(AQUI.parent))
import cli_modelo  # noqa: E402
import juiz  # noqa: E402

POLITICA = AQUI / "politica.md"
CASOS = AQUI / "casos.toml"
EXECUCOES = AQUI / "execucoes"
MODELO_ASSISTENTE = tomllib.loads((RAIZ / "config" / "modelos.toml").read_text(encoding="utf-8"))["labs"]["modelo"]
SISTEMA = ("Você é o assistente de reembolso de despesas de viagem. Responda só com base na política abaixo, em até 3 "
           "frases, em português. Use as palavras da política.\n\n")
OBRIGATORIOS = ("id", "pergunta", "esperado", "criterio", "avaliador")
# 3 chamadas por vez, como no Lab 2 e na eval do Bússola.
PARALELO = 3


def carregar_casos(caminho=CASOS):
    """Os casos, conferidos antes de qualquer chamada: um erro de digitação aparece logo."""
    try:
        casos = tomllib.loads(caminho.read_text(encoding="utf-8")).get("caso", [])
    except tomllib.TOMLDecodeError as e:
        sys.exit(f"{caminho.name} tem um erro de digitação. Confira as aspas e rode de novo. (Detalhe técnico: {e}.)")
    for n, caso in enumerate(casos, 1):
        quem = f"o caso {caso['id']}" if caso.get("id") else f"o {n}º caso"
        for campo in OBRIGATORIOS:
            if not str(caso.get(campo, "")).strip():
                sys.exit(f"{caminho.name}: {quem} não tem o campo '{campo}'.")
        if caso["avaliador"] not in ("script", "juiz"):
            sys.exit(f"{caminho.name}: {quem} tem avaliador = \"{caso['avaliador']}\". Use \"script\" ou \"juiz\".")
        if caso["avaliador"] == "script" and not str(caso.get("contem", "")).strip():
            sys.exit(f"{caminho.name}: {quem} usa o script e não diz o que procurar (o campo contem).")
    return casos


def avaliar_script(resposta, contem):
    """O script só procura o texto: não sabe se a resposta está certa por outro caminho."""
    achou = contem.lower() in resposta.lower()
    return achou, f"o script procurou \"{contem}\" e {'achou' if achou else 'não achou'}"


def tentar(caso, politica):
    r = cli_modelo.chamar(caso["pergunta"], sistema=SISTEMA + politica, modelo=MODELO_ASSISTENTE, timeout_s=120)
    if r.erro:
        return {"certo": None, "motivo": r.erro, "resposta": ""}
    if caso["avaliador"] == "script":
        certo, motivo = avaliar_script(r.texto, caso["contem"])
    else:
        certo, motivo = juiz.julgar(caso["pergunta"], r.texto, caso["criterio"])
    return {"certo": certo, "motivo": motivo, "resposta": r.texto}


def largura():
    """A largura do terminal, para quebrar o texto nos espaços: o terminal sozinho corta a palavra ao meio."""
    return max(60, shutil.get_terminal_size((100, 24)).columns - 1)


def quebrar(texto, recuo=""):
    return "\n".join(textwrap.fill(p, largura(), initial_indent=recuo, subsequent_indent=recuo)
                     for p in texto.strip().splitlines() if p.strip())


def curto(texto, n):
    """Corta no último espaço antes de n caracteres e marca o corte com reticências."""
    return texto if len(texto) <= n else texto[:n - 1].rsplit(" ", 1)[0] + "…"


def marca(certo):
    return "✓" if certo else ("?" if certo is None else "✗")


def ultima_com(cid):
    """O caso na execução mais recente em que ele rodou (uma execução com --caso só tem um caso)."""
    arquivos = sorted(EXECUCOES.glob("*-reembolso.json")) if EXECUCOES.is_dir() else []
    if not arquivos:
        sys.exit("Ainda não há execução. Rode primeiro: python3 labs/lab4/reembolso/eval.py")
    for arquivo in reversed(arquivos):
        caso = json.loads(arquivo.read_text(encoding="utf-8"))["casos"].get(cid)
        if caso:
            return caso
    sys.exit(f"O caso {cid} não rodou em nenhuma execução. Confira o id em casos.toml.")


def ver(cid):
    """As respostas de um caso, da última execução em que ele rodou. Ler as respostas vem antes de culpar a aplicação."""
    caso = ultima_com(cid)
    print("\n" + quebrar(f"{cid}: {caso['pergunta']}"))
    print(quebrar(f"Critério ({caso['avaliador']}): {caso['criterio']}") + "\n")
    for i, t in enumerate(caso["tentativas"], 1):
        print(quebrar(f"Tentativa {i}: {marca(t['certo'])}  ({t['motivo']})"))
        print(quebrar(t["resposta"], "  ") + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--k", type=int, default=3, help="quantas vezes cada caso roda (padrão 3)")
    ap.add_argument("--caso", help="roda só este caso (ex.: C4)")
    ap.add_argument("--ver", metavar="CASO", help="mostra as respostas da última execução deste caso, sem chamar modelo")
    a = ap.parse_args()
    if a.ver:
        return ver(a.ver)
    casos = carregar_casos()
    if a.caso:
        casos = [c for c in casos if c["id"] == a.caso]
        if not casos:
            sys.exit(f"Caso {a.caso} não encontrado em casos.toml.")
    msg = cli_modelo.disponivel("claude") or cli_modelo.logado()
    if msg:
        sys.exit(msg)
    politica = POLITICA.read_text(encoding="utf-8")
    print(f"\nEval do assistente de reembolso: {len(casos)} {'caso' if len(casos) == 1 else 'casos'} × {a.k} tentativas.")
    print(f"O assistente: {MODELO_ASSISTENTE}. Ele recebe a instrução abaixo, a política (politica.md) e a pergunta.")
    print(quebrar(f"\"{SISTEMA.strip()}\"", "  "))
    print(f"O juiz: {juiz.MODELO_JUIZ}. Ele recebe a pergunta, a resposta e o critério do caso.\n", flush=True)
    tarefas = [(c, t) for c in casos for t in range(a.k)]
    with ThreadPoolExecutor(PARALELO) as pool:
        resultados = list(pool.map(lambda ct: tentar(ct[0], politica), tarefas))
    por_caso = {}
    for (c, _), res in zip(tarefas, resultados):
        por_caso.setdefault(c["id"], (c, []))[1].append(res)

    print(f"{'Caso':<5} {'Avaliador':<10} {'Tentativas':<11} {'Acertos':<8} Pergunta")
    certas = tentativas = todas = 0
    for cid, (c, res) in por_caso.items():
        oks = [r["certo"] for r in res]
        certas += sum(o is True for o in oks)
        tentativas += len(oks)
        todas += all(o is True for o in oks)
        print(f"{cid:<5} {c['avaliador']:<10} {' '.join(marca(o) for o in oks):<11} "
              f"{sum(o is True for o in oks)} de {len(oks):<3} {curto(c['pergunta'], max(30, largura() - 41))}")
    print(f"\nAcerto por tentativa: {certas} de {tentativas} ({certas / tentativas:.0%})")
    print(f"Casos que acertaram TODAS as vezes (pass^{a.k}): {todas} de {len(por_caso)}\n")
    EXECUCOES.mkdir(exist_ok=True)
    nome = EXECUCOES / f"{time.strftime('%Y%m%d-%H%M%S')}-reembolso.json"
    nome.write_text(json.dumps({"modelo": MODELO_ASSISTENTE, "juiz": juiz.MODELO_JUIZ, "k": a.k, "casos": {
        cid: {k_: c[k_] for k_ in ("pergunta", "esperado", "criterio", "avaliador")} | {"tentativas": res}
        for cid, (c, res) in por_caso.items()}}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Respostas e motivos: {nome.relative_to(RAIZ)}")
    print("Para ler as respostas de um caso: python3 labs/lab4/reembolso/eval.py --ver <caso>\n")


if __name__ == "__main__":
    main()
