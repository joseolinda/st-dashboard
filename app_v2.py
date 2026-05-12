import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


st.set_page_config(page_title="Painel de Vendas", layout="wide")

st.markdown(
    """
    <style>
        :root {
            --bg: #f6f7fb;
            --card: #ffffff;
            --ink: #111827;
            --muted: #7b8190;
            --line: #edf0f6;
            --cyan: #39c3d6;
            --coral: #ff8a65;
            --amber: #f4c430;
            --violet: #7c4dff;
        }

        .stApp {
            background: var(--bg);
            color: var(--ink);
        }

        [data-testid="stSidebar"] {
            background: #ffffff;
            border-right: 1px solid var(--line);
        }

        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] label {
            color: var(--ink);
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
            max-width: 1280px;
        }

        h1, h2, h3 {
            letter-spacing: 0;
            color: var(--ink);
        }

        div[data-testid="stVerticalBlock"] > div:has(.metric-card),
        div[data-testid="stVerticalBlock"] > div:has(.chart-card) {
            gap: 1rem;
        }

        .page-title {
            font-size: 2.4rem;
            font-weight: 800;
            margin: 0 0 .25rem 0;
        }

        .page-subtitle {
            color: var(--muted);
            font-size: 1rem;
            margin-bottom: 1.5rem;
        }

        .metric-card {
            min-height: 132px;
            padding: 1.15rem 1.1rem;
            border: 1px solid var(--line);
            border-radius: 8px;
            background: var(--card);
            box-shadow: 0 18px 35px rgba(17, 24, 39, .06);
        }

        .metric-card.featured {
            color: #ffffff;
            border: 0;
            background: linear-gradient(145deg, #a98af8 0%, #7c4dff 58%, #6a35e8 100%);
            box-shadow: 0 20px 38px rgba(124, 77, 255, .28);
        }

        .metric-label {
            font-size: .92rem;
            font-weight: 800;
            line-height: 1.05;
            margin-bottom: .85rem;
        }

        .metric-value {
            font-size: 1.65rem;
            font-weight: 800;
            line-height: 1;
            margin-bottom: .45rem;
        }

        .metric-note {
            color: var(--muted);
            font-size: .82rem;
            line-height: 1.25;
        }

        .featured .metric-note {
            color: rgba(255, 255, 255, .82);
        }

        .chart-card {
            padding: 1rem 1.1rem 1.15rem;
            border: 1px solid var(--line);
            border-radius: 8px;
            background: var(--card);
            box-shadow: 0 18px 35px rgba(17, 24, 39, .055);
        }

        [data-testid="stVerticalBlockBorderWrapper"] {
            border: 1px solid var(--line);
            border-radius: 8px;
            background: var(--card);
            box-shadow: 0 18px 35px rgba(17, 24, 39, .055);
            padding: .35rem .45rem .2rem;
        }

        .section-title {
            font-size: 1.28rem;
            font-weight: 800;
            margin: 0 0 .4rem 0;
        }

        .pill {
            display: block;
            width: 100%;
            padding: .45rem .8rem;
            margin: .55rem 0;
            border-radius: 999px;
            color: #ffffff;
            font-size: .88rem;
            font-weight: 800;
            text-align: center;
        }

        .pill.cyan { background: var(--cyan); }
        .pill.coral { background: var(--coral); }
        .pill.amber { background: var(--amber); color: #7a5a00; }

        div[data-testid="stDataFrame"] {
            border: 1px solid var(--line);
            border-radius: 8px;
            overflow: hidden;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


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
    df["data_venda"] = pd.to_datetime(df["data_venda"])
    df["periodo"] = df["data_venda"].dt.strftime("%Y-%m")
    return df


def moeda(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def numero(valor):
    return f"{valor:,.0f}".replace(",", ".")


def metric_card(label, value, note, featured=False):
    classe = "metric-card featured" if featured else "metric-card"
    st.markdown(
        f"""
        <div class="{classe}">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def aplicar_layout_figura(fig, height=330):
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=8, t=18, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#111827", family="Arial"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="#edf0f6", zeroline=False)
    return fig


df = carregar_dados()

st.sidebar.markdown("## Filtros")

anos = sorted(df["ano"].dropna().unique())
ano_selecionado = st.sidebar.multiselect("Ano", anos, default=anos)

categorias = sorted(df["categoria"].dropna().unique())
categorias_selecionadas = st.sidebar.multiselect("Categoria", categorias, default=categorias)

lojas = sorted(df["nome_loja"].dropna().unique())
lojas_selecionadas = st.sidebar.multiselect("Loja", lojas, default=lojas)

formas_pagamento = sorted(df["forma_pagamento"].dropna().unique())
pagamentos_selecionados = st.sidebar.multiselect(
    "Forma de pagamento",
    formas_pagamento,
    default=formas_pagamento,
)

df_filtrado = df[
    (df["ano"].isin(ano_selecionado))
    & (df["categoria"].isin(categorias_selecionadas))
    & (df["nome_loja"].isin(lojas_selecionadas))
    & (df["forma_pagamento"].isin(pagamentos_selecionados))
].copy()

st.markdown('<div class="page-title">Painel de Vendas</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="page-subtitle">Visao executiva de faturamento, volume, lojas e mix de produtos.</div>',
    unsafe_allow_html=True,
)

if df_filtrado.empty:
    st.warning("Nenhum dado encontrado para os filtros selecionados.")
    st.stop()

faturamento_total = df_filtrado["valor_total"].sum()
quantidade_total = df_filtrado["quantidade"].sum()
numero_vendas = df_filtrado["id_venda"].nunique()
ticket_medio = faturamento_total / numero_vendas if numero_vendas else 0
lojas_ativas = df_filtrado["id_loja"].nunique()
clientes_ativos = df_filtrado["id_cliente"].nunique()

produto_lider = (
    df_filtrado.groupby("nome_produto")["valor_total"].sum().sort_values(ascending=False).index[0]
)
categoria_lider = (
    df_filtrado.groupby("categoria")["valor_total"].sum().sort_values(ascending=False).index[0]
)

metric_cols = st.columns(4)
with metric_cols[0]:
    metric_card("Faturamento Total", moeda(faturamento_total), "Receita no periodo filtrado")
with metric_cols[1]:
    metric_card("Ticket Medio", moeda(ticket_medio), "Valor medio por venda", featured=True)
with metric_cols[2]:
    metric_card("Quantidade Vendida", numero(quantidade_total), "Unidades comercializadas")
with metric_cols[3]:
    metric_card("Numero de Vendas", numero(numero_vendas), "Transacoes registradas")

metric_cols_2 = st.columns(4)
with metric_cols_2[0]:
    metric_card("Clientes Ativos", numero(clientes_ativos), "Compradores unicos")
with metric_cols_2[1]:
    metric_card("Lojas Ativas", numero(lojas_ativas), "Unidades com vendas")
with metric_cols_2[2]:
    metric_card("Produto Lider", produto_lider, "Maior faturamento")
with metric_cols_2[3]:
    metric_card("Categoria Lider", categoria_lider, "Maior participacao")

vendas_dia = (
    df_filtrado.groupby("data_venda", as_index=False)
    .agg(valor_total=("valor_total", "sum"), quantidade=("quantidade", "sum"))
    .sort_values("data_venda")
)

vendas_categoria = (
    df_filtrado.groupby("categoria", as_index=False)["valor_total"]
    .sum()
    .sort_values("valor_total", ascending=False)
)

vendas_loja = (
    df_filtrado.groupby("nome_loja", as_index=False)["valor_total"]
    .sum()
    .sort_values("valor_total", ascending=False)
    .head(10)
)

pagamento = (
    df_filtrado.groupby("forma_pagamento", as_index=False)["valor_total"]
    .sum()
    .sort_values("valor_total", ascending=False)
)

main_col, side_col = st.columns([2.2, 1])

with main_col:
    with st.container(border=True):
        st.markdown('<div class="section-title">Faturamento e Volume</div>', unsafe_allow_html=True)
        fig_tempo = go.Figure()
        fig_tempo.add_trace(
            go.Bar(
                x=vendas_dia["data_venda"],
                y=vendas_dia["valor_total"],
                name="Faturamento",
                marker_color="#ff8a65",
                opacity=.88,
            )
        )
        fig_tempo.add_trace(
            go.Scatter(
                x=vendas_dia["data_venda"],
                y=vendas_dia["quantidade"],
                name="Quantidade",
                mode="lines+markers",
                yaxis="y2",
                line=dict(color="#39c3d6", width=3),
                marker=dict(size=6),
            )
        )
        fig_tempo.update_layout(
            yaxis=dict(title="", tickprefix="R$ "),
            yaxis2=dict(title="", overlaying="y", side="right", showgrid=False),
            barmode="group",
        )
        st.plotly_chart(aplicar_layout_figura(fig_tempo, 360), use_container_width=True)

    lower_left, lower_right = st.columns(2)
    with lower_left:
        with st.container(border=True):
            st.markdown('<div class="section-title">Categorias</div>', unsafe_allow_html=True)
            fig_categoria = px.bar(
                vendas_categoria,
                x="valor_total",
                y="categoria",
                orientation="h",
                color="valor_total",
                color_continuous_scale=["#39c3d6", "#7c4dff"],
            )
            fig_categoria.update_layout(coloraxis_showscale=False)
            fig_categoria.update_yaxes(categoryorder="total ascending")
            st.plotly_chart(aplicar_layout_figura(fig_categoria, 330), use_container_width=True)

    with lower_right:
        with st.container(border=True):
            st.markdown('<div class="section-title">Top Lojas</div>', unsafe_allow_html=True)
            fig_lojas = px.bar(
                vendas_loja,
                x="nome_loja",
                y="valor_total",
                color_discrete_sequence=["#f4c430"],
            )
            fig_lojas.update_xaxes(tickangle=-35)
            st.plotly_chart(aplicar_layout_figura(fig_lojas, 330), use_container_width=True)

with side_col:
    with st.container(border=True):
        st.markdown('<div class="section-title">Mix de Pagamento</div>', unsafe_allow_html=True)
        fig_pagamento = go.Figure(
            data=[
                go.Pie(
                    labels=pagamento["forma_pagamento"],
                    values=pagamento["valor_total"],
                    hole=.68,
                    marker=dict(colors=["#7c4dff", "#39c3d6", "#ff8a65", "#f4c430", "#111827"]),
                    textinfo="percent",
                )
            ]
        )
        fig_pagamento.update_layout(showlegend=True)
        st.plotly_chart(aplicar_layout_figura(fig_pagamento, 330), use_container_width=True)

    with st.container(border=True):
        st.markdown('<div class="section-title">Atalhos OLAP</div>', unsafe_allow_html=True)
        st.markdown('<span class="pill cyan">Categoria</span>', unsafe_allow_html=True)
        st.markdown('<span class="pill coral">Loja</span>', unsafe_allow_html=True)
        st.markdown('<span class="pill amber">Forma de Pagamento</span>', unsafe_allow_html=True)

with st.container(border=True):
    st.markdown('<div class="section-title">Tabela Dinamica OLAP</div>', unsafe_allow_html=True)
    control_col_1, control_col_2 = st.columns([1.2, 1])
    with control_col_1:
        dimensao_linha = st.selectbox(
            "Dimensao",
            ["categoria", "nome_produto", "nome_loja", "cidade_cliente", "forma_pagamento", "ano", "mes"],
        )
    with control_col_2:
        medida = st.selectbox("Medida", ["valor_total", "quantidade"])

    tabela_olap = (
        df_filtrado.groupby(dimensao_linha, as_index=False)[medida]
        .sum()
        .sort_values(medida, ascending=False)
    )
    st.dataframe(tabela_olap, use_container_width=True, hide_index=True)

with st.expander("Dados detalhados", expanded=False):
    st.dataframe(df_filtrado, use_container_width=True, hide_index=True)
