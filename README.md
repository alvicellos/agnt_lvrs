# 📚 Agente Bibliográfico

Assistente conversacional de inteligência artificial para localizar livros em catálogos de bibliotecas universitárias e pesquisar alternativas de compra em lojas e plataformas comerciais.

O projeto busca facilitar o acesso à literatura, priorizando a consulta a bibliotecas antes da aquisição de um livro. A interação ocorre em linguagem natural, com memória durante a sessão e links para as fontes consultadas.

## Problema e solução

A localização de um livro pode exigir pesquisas em diferentes catálogos de bibliotecas, cada qual com sua própria interface. Quando não há exemplares acessíveis para empréstimo, o leitor ainda precisa procurar alternativas em livrarias, sebos e plataformas de venda, comparar edições e verificar preços. Esse processo envolve consultas repetitivas e a consolidação manual de informações dispersas.

Como solução, o projeto propõe um agente bibliográfico conversacional que integra os catálogos da UFSC e da UNIFESP e uma ferramenta de pesquisa comercial. A partir de uma solicitação em linguagem natural, o agente seleciona a ferramenta adequada, consolida os resultados e apresenta metadados, preços indicativos e links para as fontes. A memória da sessão permite fazer perguntas complementares sobre o mesmo livro sem repetir seu título ou autor.

A consulta aos catálogos é priorizada nas solicitações de localização de livros; a pesquisa comercial é uma alternativa quando o usuário não encontra exemplares disponíveis, não obtém resultados bibliográficos ou deseja comprar o livro. O agente não verifica diretamente a disponibilidade para empréstimo nem garante a existência de estoque comercial: essas informações devem ser confirmadas nas fontes originais.

- Pesquisa de títulos e palavras-chave em múltiplos catálogos bibliográficos.
- Recuperação de título, autor, ISBN, editora, ano, instituição e endereço do registro no catálogo.
- Pesquisa de ofertas comerciais e preços indicativos.
- Interpretação de resultados e condições de pagamento por um modelo de linguagem.
- Seleção de ferramentas por *tool calling*.
- Memória conversacional para perguntas complementares e mudança de livro.
- Interface web em Streamlit, com opção de iniciar uma nova conversa.

## Fontes de informação

| Fonte | Finalidade |
|---|---|
| [UFSC — Biblioteca Universitária](https://pergamum.ufsc.br/) | Catálogo bibliográfico via SRU |
| [UNIFESP — Biblioteca](https://biblioteca.unifesp.br/) | Catálogo bibliográfico via SRU |
| [SerpAPI](https://serpapi.com/) | Resultados de pesquisa comercial na web |

As consultas bibliográficas utilizam o protocolo **SRU (Search/Retrieve via URL)**, com expressões CQL e respostas MARCXML. A pesquisa comercial utiliza resultados orgânicos do Google por meio da SerpAPI.

## Arquitetura

```mermaid
flowchart TD
    U[Usuário] <--> S[Interface Streamlit]
    S <--> A[Agente Python / LangChain]
    A <--> M[GPT-OSS 20B via Groq]
    A <--> H[Memória da sessão]
    A <--> B[Ferramenta de consulta bibliográfica]
    A <--> P[Ferramenta de pesquisa comercial]
    B --> F[UFSC e UNIFESP via SRU]
    P --> G[SerpAPI]
```

O modelo interpreta a solicitação e seleciona uma das duas ferramentas, quando necessário. O código Python executa a consulta, devolve os resultados ao modelo e armazena as mensagens no histórico da sessão. O modelo interpreta os dados recuperados e apresenta uma resposta em linguagem natural.

A implementação foi inicialmente desenvolvida com Z39.50 e YAZ no Google Colab. A migração para SRU permitiu eliminar a dependência do executável YAZ, os arquivos temporários e a necessidade de instalações externas ao ambiente Python.

## Tecnologias

| Tecnologia | Aplicação |
|---|---|
| Python | Implementação e orquestração |
| Streamlit | Interface conversacional e estado da sessão |
| LangChain | Integração do modelo, mensagens e ferramentas |
| Groq API / GPT-OSS 20B | Inferência do modelo de linguagem |
| SRU / CQL / MARCXML | Consulta e representação de registros bibliográficos |
| PyMARC | Processamento dos registros MARCXML |
| Requests | Requisições HTTP |
| SerpAPI | Pesquisa comercial |
| python-dotenv | Configuração de credenciais |
| Pandas | Apoio aos testes e inspeção de resultados |

## Estrutura do projeto

```text
agente_bibliografico/
├── app.py             # Interface Streamlit
├── agente.py          # Modelo, ferramentas e orquestração
├── bibliotecas.py     # Consultas SRU e processamento MARCXML
├── precos.py          # Pesquisa comercial via SerpAPI
├── prompts.py         # Instruções do agente
├── requirements.txt   # Dependências Python
├── .env.example       # Modelo de configuração
├── .gitignore         # Arquivos excluídos do Git
└── README.md          # Documentação
```

## Instalação e execução

### 1. Pré-requisitos

- Python 3.12 recomendado.
- Conexão com a internet e acesso aos servidores bibliográficos.
- Chaves próprias da [Groq](https://console.groq.com/keys) e da [SerpAPI](https://serpapi.com/).

Não é necessário instalar YAZ, Docker ou qualquer executável bibliográfico externo.

### 2. Preparar o ambiente

Baixe ou clone este repositório e abra um terminal na pasta do projeto.

```bash
python -m venv .venv
```

Ative o ambiente virtual:

**Windows (PowerShell)**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Linux/macOS**

```bash
source .venv/bin/activate
```

Instale as dependências:

```bash
python -m pip install -r requirements.txt
```

### 3. Configurar as credenciais

Copie o arquivo `.env.example` para um novo arquivo chamado `.env`, na raiz do projeto, e preencha as variáveis:

```dotenv
GROQ_API_KEY=sua_chave_groq
SERPAPI_KEY=sua_chave_serpapi
```

**Nunca publique o arquivo `.env` nem as chaves de API.** O arquivo de exemplo deve permanecer sem credenciais reais.

### 4. Iniciar a aplicação

```bash
python -m streamlit run app.py
```

Abra o endereço local indicado no terminal (normalmente `http://localhost:8501`).

## Exemplos de interação

Uma possível sequência de conversa:

1. "Procuro o livro Aprendendo Python."
2. "Qual é o ISBN desse livro?"
3. "Não encontrei exemplares disponíveis para empréstimo. Quais são as opções de compra?"
4. "Existem exemplares usados?"
5. "Agora procure o livro Neurociência do comportamento."

Outras solicitações possíveis:

- "Estou procurando livros sobre neuroanatomia."
- "Procure The Elements of Statistical Learning."
- "Quero comprar Cem bilhões de neurônios, de Roberto Lent."

O botão **Nova conversa** limpa tanto o histórico interno do agente quanto as mensagens exibidas.

## Testes e validação

O desenvolvimento foi conduzido de forma incremental, com provas de conceito no Colab, testes das ferramentas separadamente e validação integrada no VSCode e na interface Streamlit.

A migração para SRU foi validada com os seguintes resultados (limite de cinco registros por instituição):

| Consulta | UFSC | UNIFESP | Total recuperado |
|---|---:|---:|---:|
| Aprendendo Python | 1 | 1 | 2 |
| Neurociência do comportamento | 3 | 3 | 6 |
| Cem bilhões de neurônios | 3 | 5 | 8 |
| Python | 5 | 5 | 10 |

### Casos de uso testados e resultados observados

| Caso de uso | Resultado observado |
|---|---|
| Localizar *Aprendendo Python* | Dois registros recuperados, um na UFSC e outro na UNIFESP, com o mesmo ISBN (9788577800131) e links para os catálogos. |
| Fazer perguntas complementares sobre o livro | O agente recuperou o título e o autor de *Cem bilhões de neurônios* a partir do histórico, sem que o usuário precisasse repeti-los. |
| Consultar livros sobre neuroanatomia | Foram retornados cinco registros de cada instituição, respeitando o limite de busca. |
| Pesquisar um título não localizado nos catálogos | Para *Introdução à aprendizagem estatística*, a busca não retornou registros. O agente informou a ausência de resultados e ofereceu uma consulta comercial. |
| Pesquisar alternativas de compra | Para *Cem bilhões de neurônios*, a ferramenta comercial recuperou preços indicativos de R$ 700,00 na Amazon e R$ 741,00 na Martins Fontes Paulista, além de links sem preço recuperado. |
| Pesquisar exemplares usados | Em um teste com *Cem bilhões de neurônios*, foi recuperado um anúncio identificado como usado no Mercado Livre, sem preço. Em um teste com *Aprendendo Python*, o agente informou não ter encontrado anúncios de usados nos resultados consultados. |
| Alterar o contexto da conversa | O agente consultou um novo título quando solicitado, sem manter o livro anterior como objeto da pesquisa. |
| Iniciar uma nova conversa | Na interface Streamlit, foi confirmado que o botão de reinicialização apagou o histórico da conversa. |

Os preços acima reproduzem resultados dos testes, não cotações vigentes ou ofertas verificadas diretamente. A inexistência de resultados em uma consulta também não demonstra a ausência do livro em todos os acervos ou lojas. Valores de parcelas não devem ser confundidos com o preço total do exemplar.

Foram verificados a recuperação de metadados e links, o processamento de caracteres acentuados, a pesquisa com múltiplos termos, a consulta comercial, o uso da memória, a mudança de contexto e a reinicialização da conversa. Os resultados representam testes manuais do protótipo, não uma avaliação estatística de acurácia.

A configuração do modelo utiliza `temperature=0`, `reasoning_effort="low"` e limite de 2.048 tokens de geração. A redução do esforço de raciocínio ajudou a evitar respostas vazias durante os testes. O agente também possui um limite de iterações e tratamento básico de falhas de consulta e de limites da API.

### Problemas identificados durante os testes

- No protótipo inicial com Z39.50, solicitar cinco registros quando apenas um estava disponível provocava um erro de recuperação (*Present request out of range*). A correção da quantidade solicitada e a posterior migração para SRU permitiram recuperar corretamente títulos como *Aprendendo Python*.
- As primeiras consultas comerciais retornaram produtos não relacionados ao livro. O uso da pesquisa orgânica permitiu obter resultados mais pertinentes, embora ainda seja necessário filtrar referências sem oferta comercial e distinguir preços integrais de valores de parcelas.
- Durante os testes conversacionais, o limite de tokens da Groq causou erros e uma resposta vazia por esgotamento do limite de geração. A redução do esforço de raciocínio e do contexto utilizado nos testes permitiu obter uma resposta completa.

Esses casos mostram a importância de testar isoladamente as ferramentas e depois verificar seu funcionamento em conjunto com o modelo.

## Reflexão sobre a contribuição do agente

Em uma abordagem manual, o leitor precisaria acessar separadamente cada catálogo, repetir os termos de pesquisa, identificar as edições, comparar ISBNs, copiar os links e, se necessário, iniciar novas buscas em lojas e sebos. O agente reúne essas operações em uma interface conversacional, automatizando a seleção das ferramentas, a recuperação de dados e a organização dos resultados.

| Etapa | Abordagem manual | Abordagem com o agente |
|---|---|---|
| Pesquisa bibliográfica | Repetir a consulta em cada catálogo. | Consultar as instituições integradas em uma única solicitação. |
| Comparação de registros | Inspecionar e reunir metadados manualmente. | Apresentar títulos, autores, ISBNs e instituições em uma resposta consolidada. |
| Pesquisa comercial | Buscar separadamente em plataformas de venda. | Acionar a ferramenta de pesquisa comercial e reunir os resultados obtidos. |
| Perguntas complementares | Retomar as informações e pesquisas anteriores. | Utilizar o histórico da sessão para preservar o contexto. |
| Verificação final | Conferir exemplares e ofertas nas fontes. | Utilizar os links fornecidos para realizar a mesma verificação. |

Um exemplo observado foi a busca por *Aprendendo Python*, que reuniu os registros da UFSC e da UNIFESP e identificou o ISBN comum em uma única resposta. Os testes de memória também demonstraram a possibilidade de dar continuidade à pesquisa sem repetir informações já fornecidas.

A principal contribuição do agente é reduzir a repetição de tarefas e facilitar a descoberta de alternativas de acesso à literatura. O benefício é qualitativo: não foram realizadas medições controladas de tempo, custo ou precisão em comparação com a pesquisa manual.

O agente atua como mediador das fontes de informação, e não como substituto da verificação humana. A decisão sobre empréstimo ou compra continua dependendo da confirmação da disponibilidade, das condições do exemplar e do preço real. A integração de novos catálogos poderá ampliar o alcance dessa abordagem sem exigir que o usuário aprenda uma nova interface para cada instituição.

## Limitações conhecidas

- O MVP consulta apenas os dois catálogos cadastrados; não representa todos os acervos do país.
- A presença de um registro bibliográfico não comprova a disponibilidade do exemplar para empréstimo. É necessário consultar a seção de exemplares no catálogo da instituição.
- A pesquisa bibliográfica usa o campo de título, com limite de resultados por biblioteca; não é uma busca exaustiva por assunto.
- Os preços são indicativos, extraídos de resultados de busca. Valores, frete, edição, condição e estoque precisam ser conferidos no anúncio original.
- O modelo pode interpretar incorretamente metadados, repetir consultas ou deixar de acionar a busca comercial automaticamente. As instruções do agente reduzem esses riscos, mas não garantem sua eliminação.
- A indicação da cidade é institucional; a aplicação ainda não ordena bibliotecas por proximidade nem identifica o campus de cada exemplar.
- O histórico é temporário, mantido na sessão, e pode aumentar o consumo de tokens ao longo da conversa.
- As consultas dependem da disponibilidade dos serviços externos e das cotas das APIs. As solicitações e os resultados das ferramentas são enviados à Groq para processamento.

## Possíveis evoluções

- Ampliar a quantidade de instituições integradas.
- Incorporar localização aproximada e ordenação geográfica.
- Aprimorar a busca bibliográfica por autor, ISBN e assunto.
- Reduzir chamadas comerciais repetidas com cache.
- Melhorar a filtragem e a associação entre registros bibliográficos e ofertas.
- Adicionar testes automatizados e métricas de qualidade.

## Declaração de uso de inteligência artificial generativa

Foi utilizado o ChatGPT (OpenAI, versão GPT-6.2) como ferramenta de apoio à concepção do projeto, ao desenvolvimento e à revisão do código, à realização de testes e à elaboração da documentação. Acesso em: , acesso em 06/12/2026. O autor assume integral responsabilidade pela revisão, validação e conteúdo final do trabalho.

## Referências técnicas

- [Library of Congress — SRU e CQL](https://www.loc.gov/standards/sru/)
- [UFSC — Dados abertos bibliográficos](https://decti.bu.ufsc.br/catalogacao/dados-abertos/)
- [PyMARC](https://pymarc.readthedocs.io/)
- [Groq — Tool calling](https://console.groq.com/docs/tool-use/overview)
- [LangChain — ChatGroq](https://docs.langchain.com/oss/python/integrations/chat/groq)
- [SerpAPI — Google Search API](https://serpapi.com/search-api)
- [Streamlit](https://docs.streamlit.io/)
