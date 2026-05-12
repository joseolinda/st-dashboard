import pandas as pd


def executar_etl():
    clientes = pd.read_csv("dados/clientes.csv")
    produtos = pd.read_csv("dados/produtos.csv")
    lojas = pd.read_csv("dados/lojas.csv")
    vendas = pd.read_csv("dados/vendas.csv")

    vendas["data_venda"] = pd.to_datetime(vendas["data_venda"])

    # Dimensão tempo
    dim_tempo = vendas[["data_venda"]].drop_duplicates().copy()
    dim_tempo["id_tempo"] = range(1, len(dim_tempo) + 1)
    dim_tempo["ano"] = dim_tempo["data_venda"].dt.year
    dim_tempo["mes"] = dim_tempo["data_venda"].dt.month
    dim_tempo["dia"] = dim_tempo["data_venda"].dt.day
    dim_tempo["nome_mes"] = dim_tempo["data_venda"].dt.month_name()

    # Dimensões
    dim_cliente = clientes.copy()
    dim_produto = produtos.copy()
    dim_loja = lojas.copy()

    # Construção da tabela fato
    fato_vendas = vendas.merge(
        produtos[["id_produto", "preco"]],
        on="id_produto",
        how="left"
    )

    fato_vendas = fato_vendas.merge(
        dim_tempo[["id_tempo", "data_venda"]],
        on="data_venda",
        how="left"
    )

    fato_vendas["valor_unitario"] = fato_vendas["preco"]
    fato_vendas["valor_total"] = fato_vendas["quantidade"] * fato_vendas["valor_unitario"]

    fato_vendas = fato_vendas[
        [
            "id_venda",
            "id_tempo",
            "id_cliente",
            "id_produto",
            "id_loja",
            "quantidade",
            "valor_unitario",
            "valor_total",
            "forma_pagamento"
        ]
    ]

    return dim_cliente, dim_produto, dim_loja, dim_tempo, fato_vendas


if __name__ == "__main__":
    dim_cliente, dim_produto, dim_loja, dim_tempo, fato_vendas = executar_etl()

    dim_cliente.to_csv("dados/dim_cliente.csv", index=False)
    dim_produto.to_csv("dados/dim_produto.csv", index=False)
    dim_loja.to_csv("dados/dim_loja.csv", index=False)
    dim_tempo.to_csv("dados/dim_tempo.csv", index=False)
    fato_vendas.to_csv("dados/fato_vendas.csv", index=False)

    print("ETL executado com sucesso.")