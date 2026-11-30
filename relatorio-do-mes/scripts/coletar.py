#!/usr/bin/env python3
"""Lê o canal público do YouTube (yt-dlp) e monta o JSON do relatório de um mês.

Uso: python3 coletar.py AAAA-MM saida.json --canal @SEUCANAL --nome "Nome do canal" [--inscritos "5,3 mil"]
O total de inscritos vem da página do canal (o YouTube mostra arredondado); passe o que aparece lá.
"""
import argparse
import collections
import json
import subprocess
from datetime import date

MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
         "setembro", "outubro", "novembro", "dezembro"]


def ler_canal(CANAL):
    linhas = []
    for aba in ("videos", "shorts"):
        out = subprocess.run(["yt-dlp", "--skip-download", "--ignore-errors", "--no-warnings", "--print",
                              f"{aba}\t%(id)s\t%(upload_date)s\t%(view_count)s\t%(title)s", f"{CANAL}/{aba}"],
                             capture_output=True, text=True, timeout=900).stdout
        for l in out.splitlines():
            p = l.split("\t", 4)
            if len(p) == 5 and p[3].isdigit() and p[2].isdigit():
                linhas.append({"tipo": "longo" if p[0] == "videos" else "short", "id": p[1],
                               "data": p[2], "views": int(p[3]), "titulo": p[4]})
    return linhas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mes")
    ap.add_argument("saida")
    ap.add_argument("--inscritos", default="—")
    ap.add_argument("--canal", required=True, help="@ do canal, ex.: @SEUCANAL")
    ap.add_argument("--nome", default="", help="nome do canal que aparece no PDF")
    a = ap.parse_args()
    ano, m = map(int, a.mes.split("-"))
    ant = f"{ano - (m == 1)}-{(m - 2) % 12 + 1:02d}"
    handle = a.canal if a.canal.startswith("@") else "@" + a.canal
    vids = ler_canal(f"https://www.youtube.com/{handle}")
    total = sum(v["views"] for v in vids)
    por_mes = collections.defaultdict(list)
    for v in vids:
        por_mes[f"{v['data'][:4]}-{v['data'][4:6]}"].append(v)
    doMes, doAnt = por_mes[a.mes], por_mes[ant]
    soma = lambda l: sum(v["views"] for v in l)
    conta = lambda l, t: sum(1 for v in l if v["tipo"] == t)
    nome, nome_ant = MESES[m - 1], MESES[int(ant[5:]) - 1]
    hoje = date.today()
    fechado = (hoje.year, hoje.month) > (ano, m)
    ult = {2: 29 if ano % 4 == 0 else 28, 4: 30, 6: 30, 9: 30, 11: 30}.get(m, 31)
    periodo = f"1 a {ult if fechado else hoje.day} de {nome} de {ano}" + ("" if fechado else " (até hoje)")
    pct = round(soma(doMes) / total * 100) if total else 0

    dados = {
        "canal": a.nome or handle, "mes": a.mes, "mes_nome": f"{nome.capitalize()} de {ano}",
        "periodo": periodo, "anterior_nome": nome_ant.capitalize(),
        "fonte": f"canal público do YouTube ({handle}), lido em {hoje:%d/%m/%Y}",
        "nota_rodape": "Views = todas as views dos vídeos lançados no mês",
        "cards": [
            {"rotulo": f"Views dos vídeos de {nome}", "valor": soma(doMes), "anterior": soma(doAnt),
             "nota": (f"{nome_ant.capitalize()}: {soma(doAnt):,}".replace(",", ".") if doAnt
                      else f"soma das views dos {len(doMes)} vídeos do mês")},
            {"rotulo": "Vídeos lançados", "valor": len(doMes), "anterior": len(doAnt),
             "nota": f"{conta(doMes, 'longo')} longos e {conta(doMes, 'short')} shorts"
                     + (f" · {nome_ant}: {len(doAnt)}" if doAnt else "")},
            {"rotulo": "Total de inscritos", "valor": a.inscritos, "nota": "como aparece no canal hoje (arredondado)"},
            {"rotulo": f"Peso de {nome} no canal", "valor": f"{pct}%",
             "nota": f"das {total:,} views do canal inteiro".replace(",", ".")},
        ],
        "sub_top": f"Os vídeos lançados em {nome} com mais views (todas as views deles são do mês).",
        "top": [{"titulo": v["titulo"], "tipo": v["tipo"], "views_mes": v["views"], "views_total": v["views"],
                 "lancado": f"{v['data'][6:]}/{v['data'][4:6]}"}
                for v in sorted(doMes, key=lambda v: -v["views"])[:5]],
    }
    with open(a.saida, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
    print(json.dumps(dados["cards"], ensure_ascii=False, indent=1))
    for v in dados["top"]:
        print(v["views_mes"], v["titulo"])


if __name__ == "__main__":
    main()
