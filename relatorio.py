"""Automação de relatório de vendas e estoque a partir de CSV.

Lê um CSV com colunas: produto, sku, quantidade_vendida, preco_unitario,
estoque_atual, estoque_minimo — e gera um resumo com totais, top produtos
por receita e itens em nível de reposição, em Markdown e CSV.

Uso:
    python relatorio.py dados/vendas_exemplo.csv
    python relatorio.py dados/vendas_exemplo.csv --saida relatorio.md --top 5

Projeto de estudo/portfólio, sem dependências externas (só biblioteca padrão).
"""
import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

COLUNAS = ["produto", "sku", "quantidade_vendida", "preco_unitario",
           "estoque_atual", "estoque_minimo"]


def ler_csv(caminho):
    """Lê e valida o CSV, retornando lista de dicts tipados."""
    linhas = []
    with open(caminho, newline="", encoding="utf-8-sig") as f:
        leitor = csv.DictReader(f)
        faltando = [c for c in COLUNAS if c not in (leitor.fieldnames or [])]
        if faltando:
            raise ValueError(f"colunas faltando no CSV: {', '.join(faltando)}")
        for numero, linha in enumerate(leitor, start=2):
            try:
                linhas.append({
                    "produto": linha["produto"].strip(),
                    "sku": linha["sku"].strip(),
                    "quantidade_vendida": int(linha["quantidade_vendida"]),
                    "preco_unitario": float(linha["preco_unitario"].replace(",", ".")),
                    "estoque_atual": int(linha["estoque_atual"]),
                    "estoque_minimo": int(linha["estoque_minimo"]),
                })
            except (ValueError, AttributeError) as exc:
                raise ValueError(f"linha {numero} inválida: {linha}") from exc
    return linhas


def resumir(linhas, top=3):
    """Calcula totais, top produtos por receita e estoque baixo."""
    por_produto = defaultdict(lambda: {"produto": "", "sku": "",
                                       "quantidade_vendida": 0, "receita": 0.0,
                                       "estoque_atual": 0, "estoque_minimo": 0})
    for linha in linhas:
        item = por_produto[linha["sku"]]
        item["produto"] = linha["produto"]
        item["sku"] = linha["sku"]
        item["quantidade_vendida"] += linha["quantidade_vendida"]
        item["receita"] += linha["quantidade_vendida"] * linha["preco_unitario"]
        # estoque é foto do momento: fica o último valor informado
        item["estoque_atual"] = linha["estoque_atual"]
        item["estoque_minimo"] = linha["estoque_minimo"]

    produtos = list(por_produto.values())
    return {
        "total_produtos": len(produtos),
        "total_itens_vendidos": sum(p["quantidade_vendida"] for p in produtos),
        "receita_total": round(sum(p["receita"] for p in produtos), 2),
        "top_produtos": sorted(produtos, key=lambda p: p["receita"],
                               reverse=True)[:top],
        "estoque_baixo": sorted(
            [p for p in produtos if p["estoque_atual"] <= p["estoque_minimo"]],
            key=lambda p: p["estoque_atual"] - p["estoque_minimo"]),
    }


def moeda(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def gerar_markdown(resumo):
    linhas = [
        "# Relatório de vendas e estoque",
        "",
        f"- **Produtos analisados:** {resumo['total_produtos']}",
        f"- **Itens vendidos:** {resumo['total_itens_vendidos']}",
        f"- **Receita total:** {moeda(resumo['receita_total'])}",
        "",
        "## Top produtos por receita",
        "",
        "| Produto | SKU | Vendidos | Receita |",
        "|---|---|---:|---:|",
    ]
    for p in resumo["top_produtos"]:
        linhas.append(f"| {p['produto']} | {p['sku']} | "
                      f"{p['quantidade_vendida']} | {moeda(p['receita'])} |")
    linhas += ["", "## Estoque em nível de reposição", ""]
    if resumo["estoque_baixo"]:
        linhas += ["| Produto | SKU | Estoque atual | Mínimo |",
                   "|---|---|---:|---:|"]
        for p in resumo["estoque_baixo"]:
            linhas.append(f"| {p['produto']} | {p['sku']} | "
                          f"{p['estoque_atual']} | {p['estoque_minimo']} |")
    else:
        linhas.append("Nenhum produto abaixo do estoque mínimo. ✅")
    return "\n".join(linhas) + "\n"


def gerar_csv_resumo(resumo, caminho):
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["produto", "sku", "quantidade_vendida", "receita",
                           "estoque_atual", "estoque_minimo", "estoque_baixo"])
        for p in resumo["top_produtos"]:
            escritor.writerow([p["produto"], p["sku"], p["quantidade_vendida"],
                               f"{p['receita']:.2f}", p["estoque_atual"],
                               p["estoque_minimo"],
                               "sim" if p["estoque_atual"] <= p["estoque_minimo"] else "não"])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv", help="arquivo CSV de vendas/estoque")
    parser.add_argument("--saida", default="relatorio.md",
                        help="arquivo Markdown de saída (padrão: relatorio.md)")
    parser.add_argument("--top", type=int, default=3,
                        help="quantidade de produtos no ranking (padrão: 3)")
    args = parser.parse_args(argv)

    try:
        linhas = ler_csv(args.csv)
    except (OSError, ValueError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1

    resumo = resumir(linhas, top=args.top)
    Path(args.saida).write_text(gerar_markdown(resumo), encoding="utf-8")
    csv_saida = str(Path(args.saida).with_suffix(".csv"))
    gerar_csv_resumo(resumo, csv_saida)
    print(f"Relatório gerado: {args.saida} e {csv_saida} "
          f"({resumo['total_produtos']} produtos, "
          f"receita {moeda(resumo['receita_total'])}, "
          f"{len(resumo['estoque_baixo'])} em nível de reposição)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
