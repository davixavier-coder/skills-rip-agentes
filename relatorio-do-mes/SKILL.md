---
name: relatorio-do-mes
description: Relatório do mês de um canal do YouTube — lê o canal público (views de cada vídeo, data de lançamento e total de inscritos) e gera um PDF de uma página com os números do mês, a comparação com o mês anterior e os 5 vídeos que mais cresceram. Use quando a pessoa disser "relatório do mês", "relatorio-do-mes", "como foi o mês do canal", "fecha o mês do canal", "PDF do mês", ou quando a tarefa agendada do dia 1 rodar.
---

# Relatório do mês do canal

**Pra quem é:** pro dono do canal. Serve pra ver de relance se o canal está crescendo no ritmo certo comparado com o
mês anterior, e quais vídeos estão puxando esse crescimento. Nada de texto de venda, nada de meta inventada.

**Fonte: o canal público do YouTube, não o YouTube Studio.** Não peça login nem abra o Studio.

## Antes da primeira vez

Pergunte uma vez só e anote aqui embaixo, pra não perguntar de novo:
- o @ do canal (ex.: `@SEUCANAL`);
- o nome que deve aparecer no PDF (ex.: "Meu Canal | Tema").

Canal: `@SEUCANAL` · Nome no PDF: `Nome do canal`

Precisa ter `python3`, `yt-dlp` e o Google Chrome instalados. Se faltar algum, avise e ofereça instalar.

## Como fazer (2 comandos)

Sem argumento, o mês é o que acabou. Com argumento (`2026-10`, "outubro"), é aquele mês. Se o mês ainda não fechou,
o PDF diz "(até hoje)".

1. Abra `https://www.youtube.com/@SEUCANAL/videos` no navegador e leia o total de inscritos do cabeçalho
   (ex.: "5.3K subscribers" → "5,3 mil").
2. Rode (leva 1–2 min, o yt-dlp lê todos os vídeos e shorts):

```bash
python3 ~/.claude/skills/relatorio-do-mes/scripts/coletar.py AAAA-MM /caminho/dados.json --canal @SEUCANAL --nome "Nome do canal" --inscritos "5,3 mil"
python3 ~/.claude/skills/relatorio-do-mes/scripts/gerar_pdf.py /caminho/dados.json
```

O PDF sai em `~/Downloads/relatorios/relatorio-AAAA-MM.pdf` (Chrome headless, fonte Inter em `assets/`, fundo claro
e laranja de destaque). Pra trocar um texto, edite o JSON e rode só o `gerar_pdf.py` de novo.

## O que entra na página

- **4 cartões:** views dos vídeos lançados no mês · vídeos lançados (longos e shorts) · total de inscritos (como
  aparece no canal) · peso do mês nas views do canal inteiro. Os que têm mês anterior com número mostram ↑/↓ em %.
  Se o mês anterior não teve vídeo (ou deu 0), o cartão fica sem pílula e sem nota de comparação.
  **Nunca escreva "outubro: nenhum vídeo", "setembro: 0" ou parecido**: isso não diz nada. Só entra comparação que
  tenha um número de verdade pra comparar (vale também pro "comparado com X" do cabeçalho).
- **Os 5 vídeos que mais cresceram:** os lançados no mês com mais views, com a data de lançamento.

**Limite da fonte pública (diga isso se perguntarem):** o canal público não mostra horas assistidas, inscritos
ganhos por mês nem quanto um vídeo antigo ganhou no mês. Por isso "views do mês" = views dos vídeos lançados no mês,
e o top 5 é dos vídeos do mês. Nunca invente esses números.

## Regras

- Só os números do canal público. Nada de estimativa.
- Só leitura: não clique em nada no YouTube além de abrir a página.
- Não envie o PDF pra ninguém (WhatsApp, e-mail, Slack) sem a pessoa aprovar.

## Pronto quando

Antes de mostrar, confira e marque **passou / não passou**, com a prova:

- Cada número do PDF bate com o canal? Compare as views dos 5 vídeos e os inscritos com o que aparece na aba
  Vídeos do canal (lá vem arredondado: 168.638 ↔ "168K").
- O PDF cabe numa página só? (o `gerar_pdf.py` imprime `páginas: 1` e falha se tiver mais).

## Feedback vira regra

Toda vez que a pessoa reprovar alguma coisa no relatório ("tira isso", "não gostei"), escreva a regra nova aqui
nesta skill, com a data, pra nunca mais repetir.

## Rodar sozinho todo mês

Se a pessoa pedir, agende uma tarefa: "todo dia 1º às 8h da manhã, rode a skill relatorio-do-mes e me mostre o PDF".
