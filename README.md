# 🤖 Automação de Relatórios em Python (CSV → Markdown/CSV)

Script que automatiza um relatório que muita empresa ainda faz na mão: lê um CSV de vendas/estoque e gera um resumo com **totais, top produtos por receita e itens em nível de reposição**, em Markdown (para ler/compartilhar) e CSV (para abrir no Excel/Power BI).

> Projeto de estudo/portfólio, sem nenhuma dependência externa — só biblioteca padrão do Python. Os dados em `dados/` são fictícios, criados para demonstração.

## O que faz

- Lê e **valida** o CSV (colunas obrigatórias, tipos, linha inválida apontada pelo número)
- **Agrega por SKU**: soma vendas e receita quando o produto aparece em várias linhas
- Calcula receita total, itens vendidos e ranking de produtos
- Identifica produtos com estoque atual no mínimo ou abaixo
- Gera `relatorio.md` + `relatorio.csv` formatados em pt-BR (R$ 1.234,50)

## Tecnologias

- Python 3 (csv, argparse, collections, pathlib) · pytest

## Como rodar

```bash
git clone https://github.com/Lopinhas/automacao-relatorios-python.git
cd automacao-relatorios-python
python relatorio.py dados/vendas_exemplo.csv
```

Saída:

```
Relatório gerado: relatorio.md e relatorio.csv (6 produtos, receita R$ 2.222,50, 3 em nível de reposição)
```

Opções: `--saida outro_nome.md` muda o arquivo de saída; `--top 5` muda o tamanho do ranking.

### Formato do CSV de entrada

```csv
produto,sku,quantidade_vendida,preco_unitario,estoque_atual,estoque_minimo
Parafuso sextavado,PAR-001,320,0.85,100,20
```

## Testes

```bash
python -m pytest -q
```

Cobrem leitura/tipagem do CSV, agregação por SKU, ranking, estoque baixo, erro de coluna faltando e formatação do relatório.

## Estrutura

```
automacao-relatorios-python/
├── relatorio.py              # script principal (CLI)
├── dados/vendas_exemplo.csv  # dados fictícios de demonstração
└── tests/test_relatorio.py   # testes automatizados
```

## O que este projeto demonstra

- Automação de tarefa repetitiva de escritório/almoxarifado com Python puro
- Tratamento e validação de dados de entrada
- CLI amigável com `argparse` e mensagens de erro claras
- Código organizado em funções testáveis + testes automatizados

## Próximos passos (estudo)

- [ ] Ler planilha Excel (.xlsx) direto
- [ ] Enviar o relatório por e-mail
- [ ] Gráfico de top produtos

---

Feito por [Lucas Pereira Lopes](https://github.com/Lopinhas) · Estudante de Engenharia de Software
