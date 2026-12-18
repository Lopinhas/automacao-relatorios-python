import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from relatorio import gerar_markdown, ler_csv, moeda, resumir  # noqa: E402

CSV = """produto,sku,quantidade_vendida,preco_unitario,estoque_atual,estoque_minimo
Parafuso,PAR-001,100,1.00,10,20
Porca,POR-002,50,2.00,100,10
Parafuso,PAR-001,20,1.00,5,20
"""


@pytest.fixture()
def linhas(tmp_path):
    caminho = tmp_path / "vendas.csv"
    caminho.write_text(CSV, encoding="utf-8")
    return ler_csv(caminho)


def test_ler_csv_tipa_valores(linhas):
    assert linhas[0]["quantidade_vendida"] == 100
    assert linhas[0]["preco_unitario"] == 1.00


def test_resumo_agrega_por_sku(linhas):
    resumo = resumir(linhas)
    assert resumo["total_produtos"] == 2
    assert resumo["total_itens_vendidos"] == 170
    assert resumo["receita_total"] == 220.00  # 120x1 + 50x2


def test_top_produtos_e_estoque_baixo(linhas):
    resumo = resumir(linhas, top=1)
    assert resumo["top_produtos"][0]["sku"] == "PAR-001"
    assert [p["sku"] for p in resumo["estoque_baixo"]] == ["PAR-001"]


def test_coluna_faltando_gera_erro(tmp_path):
    caminho = tmp_path / "ruim.csv"
    caminho.write_text("produto,sku\nParafuso,PAR-001\n", encoding="utf-8")
    with pytest.raises(ValueError, match="colunas faltando"):
        ler_csv(caminho)


def test_markdown_e_moeda(linhas):
    texto = gerar_markdown(resumir(linhas))
    assert "R$ 220,00" in texto
    assert "Estoque em nível de reposição" in texto
    assert moeda(1234.5) == "R$ 1.234,50"
