#!/usr/bin/env python3
"""Gera o PDF de uma página do relatório do mês a partir de um JSON.

Uso: python3 gerar_pdf.py dados.json [saida.pdf]
"""
import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


ASSETS = Path(__file__).resolve().parent.parent / "assets"


def fonte_inter():
    """Inter guardada na própria skill (assets/), pra não depender da internet na hora do PDF."""
    css = (ASSETS / "inter.css").read_text(encoding="utf-8")
    return re.sub(r"url\((inter-[^)]+)\)", lambda m: f"url({(ASSETS / m.group(1)).as_uri()})", css)


def br(n, casas=0):
    """Número no formato brasileiro: 12.345 ou 1.234,5."""
    if n is None:
        return "—"
    s = f"{n:,.{casas}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def variacao(atual, anterior):
    if atual is None or anterior in (None, 0):
        return '<span class="var neutra">sem comparação</span>'
    p = (atual - anterior) / anterior * 100
    if abs(p) < 0.05:
        return '<span class="var neutra">= igual ao mês anterior</span>'
    classe, seta = ("sobe", "↑") if p > 0 else ("cai", "↓")
    return f'<span class="var {classe}">{seta} {br(abs(p), 1)}%</span>'


def montar_html(d):
    # cada cartão: rotulo, valor (número ou texto pronto), anterior (número ou None), nota (texto pequeno)
    cards_html = ""
    for c in d["cards"][:4]:
        v, ant = c.get("valor"), c.get("anterior")
        valor = br(v) if isinstance(v, (int, float)) else html.escape(str(v))
        pilula = variacao(v, ant) if isinstance(v, (int, float)) and isinstance(ant, (int, float)) and ant else (
            f'<span class="var neutra">{html.escape(c["pilula"])}</span>' if c.get("pilula") else "")
        cards_html += f"""
        <div class="card">
          <div class="rotulo">{html.escape(c['rotulo'])}</div>
          <div class="valor">{c.get('prefixo', '')}{valor}</div>
          {pilula}
          <div class="antes">{html.escape(c.get('nota', ''))}</div>
        </div>"""

    # "comparado com X" só quando algum cartão tem número do mês anterior de verdade
    tem_comparacao = any(isinstance(c.get("anterior"), (int, float)) and c.get("anterior") for c in d["cards"])
    comparado = f"<br>comparado com {html.escape(d['anterior_nome'].lower())}" if tem_comparacao else ""

    top = d["top"][:5]
    maior = max((v["views_mes"] for v in top), default=1) or 1
    linhas = ""
    for i, v in enumerate(top, 1):
        largura = max(3, v["views_mes"] / maior * 100)
        tipo = f'<span class="tipo">{html.escape(v["tipo"])}</span>' if v.get("tipo") else ""
        linhas += f"""
        <div class="linha">
          <div class="pos">{i}</div>
          <div class="info">
            <div class="titulo">{html.escape(v['titulo'])}{tipo}</div>
            <div class="barra"><span style="width:{largura:.1f}%"></span></div>
          </div>
          <div class="num"><b>{br(v['views_mes'])}</b><small>no mês</small></div>
          {f'<div class="num total"><b>{html.escape(v["lancado"])}</b><small>lançado</small></div>' if v.get('lancado')
           else f'<div class="num total"><b>{br(v.get("views_total"))}</b><small>total</small></div>'}
        </div>"""

    return f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<style>{fonte_inter()}</style>
<style>
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 210mm; height: 297mm; }}
body {{ font-family: Inter, sans-serif; background: #FBF7F2; color: #1C1917; padding: 16mm 15mm 12mm;
  -webkit-print-color-adjust: exact; print-color-adjust: exact; overflow: hidden; }}
.topo {{ display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 3px solid #1C1917; padding-bottom: 5mm; }}
.marca {{ font-size: 9pt; font-weight: 800; letter-spacing: .14em; color: #E8590C; text-transform: uppercase; }}
h1 {{ font-size: 30pt; font-weight: 900; letter-spacing: -.02em; line-height: 1.05; margin-top: 2mm; text-transform: uppercase; }}
.canal {{ text-align: right; font-size: 9pt; color: #57534E; line-height: 1.5; }}
.canal b {{ color: #1C1917; font-size: 11pt; }}
.cards {{ display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; margin-top: 8mm; }}
.card {{ background: #fff; border: 1px solid #E7E0D8; border-radius: 4mm; padding: 6mm 6mm 5mm; }}
.rotulo {{ font-size: 8.5pt; font-weight: 800; letter-spacing: .1em; text-transform: uppercase; color: #78716C; }}
.valor {{ font-size: 32pt; font-weight: 900; letter-spacing: -.03em; margin: 2mm 0 2.5mm; font-variant-numeric: tabular-nums; }}
.var {{ display: inline-block; font-size: 10.5pt; font-weight: 800; padding: 1mm 2.6mm; border-radius: 10mm; }}
.sobe {{ background: #DCFCE7; color: #15803D; }}
.cai {{ background: #FEE2E2; color: #B91C1C; }}
.neutra {{ background: #F5F5F4; color: #57534E; }}
.antes {{ font-size: 8.5pt; color: #78716C; margin-top: 2.5mm; }}
h2 {{ font-size: 13pt; font-weight: 900; text-transform: uppercase; letter-spacing: .02em; margin: 10mm 0 1mm; }}
.sub {{ font-size: 8.5pt; color: #78716C; margin-bottom: 4mm; }}
.linha {{ display: grid; grid-template-columns: 9mm 1fr 25mm 25mm; align-items: center; gap: 3mm;
  padding: 3.6mm 0; border-top: 1px solid #E7E0D8; }}
.pos {{ font-size: 18pt; font-weight: 900; color: #E8590C; }}
.titulo {{ font-size: 10pt; font-weight: 600; line-height: 1.3; }}
.tipo {{ font-size: 7pt; font-weight: 800; text-transform: uppercase; color: #78716C; border: 1px solid #D6D3D1; border-radius: 1mm; padding: 0 1.2mm; margin-left: 2mm; vertical-align: 1px; }}
.barra {{ height: 2mm; background: #F1EBE4; border-radius: 1mm; margin-top: 2mm; overflow: hidden; }}
.barra span {{ display: block; height: 100%; background: #E8590C; border-radius: 1mm; }}
.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
.num b {{ display: block; font-size: 12.5pt; font-weight: 800; }}
.num small {{ font-size: 7.5pt; color: #78716C; text-transform: uppercase; letter-spacing: .06em; }}
.num.total b {{ color: #57534E; font-weight: 600; }}
.rodape {{ position: absolute; left: 15mm; right: 15mm; bottom: 10mm; font-size: 7.5pt; color: #A8A29E;
  display: flex; justify-content: space-between; border-top: 1px solid #E7E0D8; padding-top: 2.5mm; }}
</style></head><body>
<div class="topo">
  <div><div class="marca">Relatório do mês</div><h1>{html.escape(d['mes_nome'])}</h1></div>
  <div class="canal"><b>{html.escape(d['canal'])}</b><br>{html.escape(d['periodo'])}{comparado}</div>
</div>
<div class="cards">{cards_html}</div>
<h2>Os 5 vídeos que mais cresceram</h2>
<div class="sub">{html.escape(d.get('sub_top', ''))}</div>
{linhas}
<div class="rodape"><span>Fonte: {html.escape(d['fonte'])}</span><span>{html.escape(d.get('nota_rodape', ''))}</span></div>
</body></html>"""


def main():
    if len(sys.argv) < 2:
        sys.exit("uso: gerar_pdf.py dados.json [saida.pdf]")
    d = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    saida = Path(sys.argv[2]) if len(sys.argv) > 2 else Path.home() / "Downloads" / "relatorios" / f"relatorio-{d['mes']}.pdf"
    saida.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        pagina = Path(tmp) / "relatorio.html"
        pagina.write_text(montar_html(d), encoding="utf-8")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        "--virtual-time-budget=8000", f"--user-data-dir={tmp}/perfil",
                        f"--print-to-pdf={saida}", pagina.as_uri()],
                       check=True, capture_output=True, timeout=120)

    try:
        from pypdf import PdfReader
        paginas = len(PdfReader(str(saida)).pages)
    except ImportError:
        paginas = saida.read_bytes().count(b"/Type /Page\n") or "?"
    print(f"pdf: {saida}")
    print(f"páginas: {paginas}")
    if paginas != 1:
        sys.exit("NÃO PASSOU: o PDF tem mais de uma página")


if __name__ == "__main__":
    main()
