import os
import json
import time

from dotenv import load_dotenv
from groq import RateLimitError
from langchain_groq import ChatGroq
from langchain_core.tools import tool

from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    AIMessage,
    ToolMessage
)

from bibliotecas import buscar_em_bibliotecas
from precos import buscar_precos
from prompts import prompt_sistema


load_dotenv()


# Instanciação do modelo

modelo = ChatGroq(
    model="openai/gpt-oss-20b",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0,
    reasoning_effort="low",
    max_tokens=2048
)


# Definição das ferramentas

@tool
def consultar_bibliotecas(titulo: str) -> list[dict]:
    """Pesquisa um livro nos catálogos das bibliotecas cadastradas."""
    return buscar_em_bibliotecas(titulo)


@tool
def consultar_precos(
    titulo: str,
    autor: str = ""
) -> list[dict]:
    """Pesquisa ofertas comerciais de um livro pelo título e autor."""
    return buscar_precos(titulo, autor)


ferramentas = [
    consultar_bibliotecas,
    consultar_precos
]

ferramentas_dict = {
    ferramenta.name: ferramenta
    for ferramenta in ferramentas
}

modelo_com_tools = modelo.bind_tools(ferramentas)


# Função principal do agente

def conversar(mensagem: str, historico: list) -> str:

    historico.append(HumanMessage(content=mensagem))

    for _ in range(4):

        mensagens = [
            SystemMessage(content=prompt_sistema),
            *historico
        ]

        try:

            resposta = modelo_com_tools.invoke(mensagens)

        except RateLimitError:

            print("Limite de tokens atingido. Aguardando 15 segundos...")
            time.sleep(15)

            resposta = modelo_com_tools.invoke(mensagens)

        if not resposta.tool_calls and not resposta.content.strip():

            resposta = AIMessage(
                content="Não consegui concluir a resposta. "
                        "Por favor, tente novamente."
            )

        historico.append(resposta)

        if not resposta.tool_calls:
            return resposta.content

        for chamada in resposta.tool_calls:

            nome = chamada["name"]
            argumentos = chamada["args"]

            print(f"Executando ferramenta: {nome}")
            print(f"Argumentos: {argumentos}")

            try:

                ferramenta = ferramentas_dict[nome]
                resultado = ferramenta.invoke(argumentos)

            except Exception:

                resultado = {
                    "erro": "Não foi possível executar a consulta."
                }

            historico.append(
                ToolMessage(
                    content=json.dumps(
                        resultado,
                        ensure_ascii=False
                    ),
                    tool_call_id=chamada["id"]
                )
            )

    aviso = "Limite de iterações atingido."

    historico.append(AIMessage(content=aviso))

    return aviso