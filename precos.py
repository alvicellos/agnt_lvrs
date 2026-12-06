import os
import re
import requests

from dotenv import load_dotenv

load_dotenv()


def buscar_precos(
    titulo: str,
    autor: str = ""
) -> list[dict]:

    api_key = os.getenv("SERPAPI_KEY")

    if not api_key:
        raise RuntimeError("Chave da SerpAPI não configurada.")

    params = {
        "engine": "google",
        "q": f'"{titulo}" {autor} comprar',
        "gl": "br",
        "hl": "pt",
        "google_domain": "google.com.br",
        "api_key": api_key
    }

    resposta = requests.get(
        "https://serpapi.com/search.json",
        params=params,
        timeout=30
    )

    if resposta.status_code != 200:
        raise RuntimeError(
            f"Erro na consulta SerpAPI: {resposta.status_code}"
        )

    dados = resposta.json()

    if dados.get("error"):
        raise RuntimeError("Falha na pesquisa comercial.")

    ofertas = []

    for item in dados.get("organic_results", []):

        trecho = item.get("snippet") or ""

        rich = item.get("rich_snippet") or {}

        for secao in rich.values():

            trecho += " " + " ".join(
                secao.get("extensions", [])
            )

        precos = re.findall(
            r"R\$\s*[\d.]+,\d{2}",
            trecho
        )

        precos = list(dict.fromkeys(precos))

        ofertas.append({
            "titulo": item.get("title"),
            "precos": precos,
            "url": item.get("link"),
            "descricao": trecho
        })

    return ofertas