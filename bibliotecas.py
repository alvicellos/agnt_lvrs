import requests
import json
import xml.etree.ElementTree as ET

from io import BytesIO
from pymarc import parse_xml_to_array


# Bibliotecas cadastradas

BIBLIOTECAS = {
    "UFSC": {
        "servidor": "http://z3950.ufsc.br:210/Default",
        "catalogo": "https://pergamum.ufsc.br/acervo/",
        "cidade": "Florianópolis",
        "uf": "SC"
    },
    "UNIFESP": {
        "servidor": "http://z3950.unifesp.br:210/Default",
        "catalogo": "https://biblioteca.unifesp.br/acervo/",
        "cidade": "São Paulo",
        "uf": "SP"
    }
}


# Pesquisa em uma biblioteca

def buscar_livros(
    titulo: str,
    servidor: str = "http://z3950.ufsc.br:210/Default",
    instituicao: str = "UFSC",
    limite: int = 5
) -> list[dict]:

    stopwords = {
        "de", "da", "do", "das", "dos", "a", "o",
        "e", "of", "the", "and", "in"
    }

    palavras = [
        palavra for palavra in titulo.lower().split()
        if palavra not in stopwords
    ]

    if not palavras or limite <= 0:
        return []

    termos = [
        f"dc.title = {json.dumps(palavra, ensure_ascii=False)}"
        for palavra in palavras
    ]

    consulta = " and ".join(termos)

    url = servidor

    if not url.startswith(("http://", "https://")):
        url = f"http://{servidor}"

    params = {
        "version": "1.1",
        "operation": "searchRetrieve",
        "query": consulta,
        "maximumRecords": limite,
        "recordSchema": "marcxml"
    }

    resposta = requests.get(
        url,
        params=params,
        timeout=30
    )

    resposta.raise_for_status()

    # Verificação de erros do protocolo SRU

    raiz = ET.fromstring(resposta.content)

    diagnosticos = raiz.findall(".//{*}diagnostic")

    if diagnosticos:
        mensagem = diagnosticos[0].findtext("{*}message")
        raise RuntimeError(f"Erro SRU: {mensagem}")

    total = raiz.findtext("{*}numberOfRecords")

    if total is None:
        raise RuntimeError("Resposta SRU inválida.")

    if int(total) == 0:
        return []

    # Processamento dos registros MARCXML

    registros = parse_xml_to_array(
        BytesIO(resposta.content),
        strict=True
    )

    if not registros:
        raise RuntimeError("Falha na recuperação dos registros.")

    livros = []

    for registro in registros:

        livros.append({
            "id": registro["001"].data,
            "titulo": registro.title,
            "autor": registro.author,
            "isbn": registro.isbn,
            "editora": registro.publisher,
            "ano": registro.pubyear,
            "instituicao": instituicao
        })

    return livros


# Pesquisa integrada em múltiplas bibliotecas

def buscar_em_bibliotecas(
    titulo: str,
    limite: int = 5
) -> list[dict]:

    resultados = []
    erros = []

    for instituicao, dados in BIBLIOTECAS.items():

        try:

            livros = buscar_livros(
                titulo=titulo,
                servidor=dados["servidor"],
                instituicao=instituicao,
                limite=limite
            )

            for livro in livros:

                livro["url_catalogo"] = (
                    dados["catalogo"] + livro["id"]
                )

                livro["cidade"] = dados["cidade"]
                livro["uf"] = dados["uf"]

                resultados.append(livro)

        except Exception as e:

            erros.append(instituicao)
            print(f"Erro na consulta à {instituicao}: {e}")

    if erros and not resultados:
        raise RuntimeError(
            "Pesquisa incompleta devido a falhas em: "
            + ", ".join(erros)
        )

    return resultados