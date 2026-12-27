import streamlit as st 
import pandas as pd
import plotly.express as px
from llm import responder

from metrics import(
    filtrar_concluidos,
    receita_total,
    total_pedidos,
    ticket_medio,
    clientes_unicos,
    taxa_cancelamento,
)

# Configurações da página - titulo à aba e no topo
st.set_page_config(page_title="Data Pilot", layout="wide")
st.title("Data Pilot - Painel de vendas")

df = pd.read_csv("data/sales_clean.csv", sep=";", decimal=",")
df["data"] = pd.to_datetime(df["data"])

# Menu lateral da página
menu = st.sidebar.radio("Menu", ["Painel", "Chat com a IA"])

if menu == "Painel":

    #Filtro por categoria
    categorias = ["Todas"] + sorted(df["categoria"].unique().tolist())
    categoria_escolhida = st.sidebar.selectbox("Categoria", categorias)

    if categoria_escolhida == "Todas":
        df_filtrado = df
    else:
        df_filtrado = df[df["categoria"] == categoria_escolhida]

# Criando cards com as métricas
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Receita total", f"R$ {receita_total(df_filtrado):,.2f}")
    col2.metric("Pedidos concluidos", total_pedidos(df_filtrado))
    col3.metric("Ticket médio", f"R$ {ticket_medio(df_filtrado):,.2f}")
    col4.metric("Clientes únicos", clientes_unicos(df_filtrado))
    col5.metric("Taxa de cancelamento", f"{taxa_cancelamento(df_filtrado):,.2f}%")

    concluidos = filtrar_concluidos(df_filtrado).copy()
    concluidos["mes"] = concluidos["data"].dt.to_period("M").astype(str)
    receita_mensal = (
        concluidos.groupby("mes")["receita"]
        .sum()
        .reset_index()
        .sort_values("mes")
    )

    fig  = px.bar (
        receita_mensal,
        x="mes",
        y="receita",
        title="Receita por mês (pedidos concluídos)",
        labels={"mes": "Mês", "receita": "Receita (R$)"}
    )
    st.plotly_chart(fig)

    top_cidades = (
        concluidos.groupby("cidade")["receita"]
        .sum()
        .reset_index()
        .sort_values("receita", ascending=False)
        .head(5)
    )

    fig_cidades = px.bar(
        top_cidades,
        x="receita",
        y="cidade",
        orientation="h",
        title="Top 5 cidades que mais vendem (pedidos concluídos)",
        labels={"receita": "Receita (R$)", "cidade": "Cidade"},
    )

    fig_cidades.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig_cidades)

else:
    st.subheader("Converse com os dados")

    if "historico" not in st.session_state:
        st.session_state.historico = []

    for msg in st.session_state.historico:
        with st.chat_message(msg["papel"]):
            st.write(msg["texto"])
            if msg.get("ferramentas"):
                st.caption(f"Ferramentas usadas: {', '.join(msg['ferramentas'])}")

    pergunta = st.chat_input(
        "Pergunte algo sobre os dados das vendas (ex.: Qual a receita de Eletrônicos?)"
    )

    if pergunta:
        st.session_state.historico.append({"papel": "user", "texto": pergunta})
        with st.chat_message("user"):
            st.write(pergunta)

        with st.chat_message("assistant"):
            with st.spinner("Consultando os dados..."):
                try:
                    resposta, usadas = responder(pergunta, df)
                except Exception as erro:
                    resposta = f"Ops! O modelo gratuito falhou desta vez. Tente novamente. ({erro})"
                    usadas = []

            st.write(resposta)
            if usadas:
                st.caption(f"Ferramentas usadas: {', '.join(usadas)}")

        st.session_state.historico.append(
            {"papel": "assistant", "texto": resposta, "ferramentas": usadas}
        )