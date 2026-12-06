import streamlit as st

from agente import conversar


st.set_page_config(
    page_title="Agente Bibliográfico",
    page_icon="📚",
    layout="wide"
)

st.title("📚 Agente Bibliográfico")

st.caption(
    "Pesquise livros em bibliotecas "
    "e encontre alternativas de compra."
)


# Inicialização da memória

if "historico" not in st.session_state:
    st.session_state.historico = []

if "mensagens" not in st.session_state:
    st.session_state.mensagens = []


# Nova conversa

if st.button("Nova conversa"):

    st.session_state.historico = []
    st.session_state.mensagens = []


# Exibição das mensagens anteriores

for mensagem in st.session_state.mensagens:

    with st.chat_message(mensagem["role"]):

        st.markdown(mensagem["content"])


# Entrada do usuário

pergunta = st.chat_input(
    "Qual livro você está procurando?"
)


if pergunta:

    st.session_state.mensagens.append({
        "role": "user",
        "content": pergunta
    })

    with st.chat_message("user"):
        st.markdown(pergunta)

    with st.chat_message("assistant"):

        with st.spinner("Consultando informações..."):

            try:

                historico = st.session_state.historico.copy()

                resposta = conversar(pergunta, historico)

                st.session_state.historico = historico

            except Exception:

                resposta = (
                    "Não foi possível concluir a consulta. "
                    "Por favor, tente novamente."
                )

        st.markdown(resposta)

    st.session_state.mensagens.append({
        "role": "assistant",
        "content": resposta
    })