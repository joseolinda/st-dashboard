import pandas as pd
import streamlit as st
import plotly.express as px


st.set_page_config(
    page_title="Painel OLAP de Vendas",
    layout="wide"
)

st.title("Painel OLAP de Vendas")
st.write("Análise de vendas a partir de um modelo dimensional simples.")


@st.cache_data
def carregar_dados():
    dim_cliente = pd.read_csv("dados/dim_cliente.csv")
    dim_produto = pd.read_csv("dados/dim_produto.csv")
    dim_loja = pd.read_csv("dados/dim_loja.csv")
    dim_tempo = pd.read_csv("dados/dim_tempo.csv")
    fato_vendas = pd.read_csv("dados/fato_vendas.csv")

    df = fato_vendas.merge(dim_cliente, on="id_cliente", how="left")
    df = df.merge(dim_produto, on="id_produto", how="left")
    df = df.merge(dim_loja, on="id_loja", how="left", suffixes=("_cliente", "_loja"))
    df = df.merge(dim_tempo, on="id_tempo", how="left")

    return df


df = carregar_dados()

st.sidebar.header("Filtros OLAP")

anos = sorted(df["ano"].unique())
ano_selecionado = st.sidebar.multiselect(
    "Ano",
    anos,
    default=anos
)

categorias = sorted(df["categoria"].unique())
categorias_selecionadas = st.sidebar.multiselect(
    "Categoria",
    categorias,
    default=categorias
)

lojas = sorted(df["nome_loja"].unique())
lojas_selecionadas = st.sidebar.multiselect(
    "Loja",
    lojas,
    default=lojas
)

formas_pagamento = sorted(df["forma_pagamento"].unique())
pagamentos_selecionados = st.sidebar.multiselect(
    "Forma de pagamento",
    formas_pagamento,
    default=formas_pagamento
)

df_filtrado = df[
    (df["ano"].isin(ano_selecionado)) &
    (df["categoria"].isin(categorias_selecionadas)) &
    (df["nome_loja"].isin(lojas_selecionadas)) &
    (df["forma_pagamento"].isin(pagamentos_selecionados))
]

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Faturamento Total", f"R$ {df_filtrado['valor_total'].sum():,.2f}")

with col2:
    st.metric("Quantidade Vendida", int(df_filtrado["quantidade"].sum()))

with col3:
    st.metric("Número de Vendas", df_filtrado["id_venda"].nunique())


st.subheader("Vendas por categoria")

vendas_categoria = df_filtrado.groupby("categoria", as_index=False)["valor_total"].sum()

fig_categoria = px.bar(
    vendas_categoria,
    x="categoria",
    y="valor_total",
    title="Faturamento por Categoria"
)

st.plotly_chart(fig_categoria, use_container_width=True)


st.subheader("Vendas por mês")

vendas_mes = df_filtrado.groupby(["ano", "mes"], as_index=False)["valor_total"].sum()
vendas_mes["periodo"] = vendas_mes["ano"].astype(str) + "-" + vendas_mes["mes"].astype(str).str.zfill(2)

fig_mes = px.line(
    vendas_mes,
    x="periodo",
    y="valor_total",
    markers=True,
    title="Evolução das Vendas por Mês"
)

st.plotly_chart(fig_mes, use_container_width=True)


st.subheader("Tabela dinâmica OLAP")

dimensao_linha = st.selectbox(
    "Escolha a dimensão para análise",
    ["categoria", "nome_produto", "nome_loja", "cidade_cliente", "forma_pagamento", "ano", "mes"]
)

medida = st.selectbox(
    "Escolha a medida",
    ["valor_total", "quantidade"]
)

tabela_olap = df_filtrado.groupby(dimensao_linha, as_index=False)[medida].sum()

st.dataframe(tabela_olap, use_container_width=True)


st.subheader("Dados detalhados")

st.dataframe(df_filtrado, use_container_width=True)