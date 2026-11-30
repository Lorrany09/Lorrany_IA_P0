# Classificador de Sentimento de Comentários

> Projeto desenvolvido para o programa **TrendsIA** — P0 (P0-PRIMEIRO-FLUXO-LLM), **nível Intermediário**: organização do código e tratamento de erros.

Aplicação em Python que recebe um comentário digitado no terminal e usa o
LLM **Gemini** para classificá-lo como **Positivo**, **Neutro** ou **Negativo**.
Nesta etapa, a solução inicial foi reorganizada em módulos com responsabilidades
separadas e passou a tratar de forma controlada os problemas previsíveis
(entrada vazia, configuração ou credencial ausente/inválida, indisponibilidade do
serviço, falha de comunicação, timeout e resposta vazia ou inesperada).

## Problema, público e uso de um LLM

**Problema:** empresas e pessoas recebem muitos comentários (avaliações, mensagens de clientes, feedbacks) e ler um por um para saber se são elogios ou reclamações toma tempo.

**Usuário ou público:** quem precisa triar comentários rapidamente, como equipes de atendimento, estudantes e profissionais que analisam feedbacks.

**Entrada:** um comentário digitado no terminal.

**Saída:** a classificação do sentimento: Positivo, Neutro ou Negativo.

**Por que um LLM?** Uma lista de palavras positivas e negativas não resolve, porque o sentimento depende do contexto, da ironia e da estrutura da frase: "não foi nada ruim" é positivo, mesmo com a palavra "ruim". O LLM interpreta a frase inteira.

## Como a solução funciona

Cada etapa do fluxo fica em um módulo próprio, e `main.py` apenas chama as etapas na ordem:

1. **Captura da entrada** (`src/entrada.py`): o usuário digita um comentário no terminal. Entradas vazias são recusadas e nada é enviado ao serviço.
2. **Carregamento da configuração** (`src/config.py`): lê e valida as variáveis do `.env`.
3. **Preparação da solicitação** (`src/requisicao.py`): monta URL, cabeçalhos e corpo. As instruções da tarefa vão na mensagem de sistema e o comentário vai na mensagem do usuário.
4. **Chamada ao modelo** (`src/client.py`): envia a requisição por `POST` à API REST do Gemini (formato "chat completions"), com a chave no cabeçalho `Authorization`, e converte falhas de autenticação, comunicação e timeout em erros compreensíveis.
5. **Tratamento da resposta** (`src/resposta.py`): extrai o texto da categoria e rejeita respostas vazias ou em formato inesperado.
6. **Apresentação do resultado** (`src/apresentacao.py`): exibe o sentimento ou, em caso de problema, uma mensagem explicando o que aconteceu.

Quando qualquer etapa falha, o programa mostra uma mensagem clara, sem exibir erro técnico
extenso (traceback) e sem expor a chave de acesso, e encerra de forma controlada.

## Provedor e modelo

- **Provedor:** Google Gemini, acessado pelo Google AI Studio.
- **Modelo:** `gemini-3.1-flash-lite`
- **Parâmetros configurados:** `temperature=0.0` (respostas mais consistentes, adequado
  a classificação), `max_tokens=1000` e `timeout=30` segundos.

## Estrutura do projeto

```
.
├── main.py                  # orquestra as etapas e encerra de forma controlada
├── src/
│   ├── entrada.py           # captura da entrada (recusa entrada vazia)
│   ├── config.py            # carregamento e validação da configuração
│   ├── requisicao.py        # preparação da solicitação
│   ├── client.py            # chamada ao LLM e tratamento de falhas de rede/HTTP
│   ├── resposta.py          # tratamento da resposta
│   ├── apresentacao.py      # exibição do resultado e das mensagens de erro
│   └── erros.py             # tipos de erro da aplicação
├── tests/                   # testes simulados (pytest + requests-mock)
│   ├── test_entrada.py
│   ├── test_config.py
│   ├── test_client.py
│   ├── test_resposta.py
│   └── test_main.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Instalação

Pré-requisitos: Python 3.9 ou superior e Git.

```bash
git clone https://github.com/Lorrany09/Lorrany_IA_P0.git
cd Lorrany_IA_P0
python -m venv .venv
```

Ative o ambiente virtual:

- Windows (PowerShell): `.venv\Scripts\Activate.ps1`
- Windows (CMD): `.venv\Scripts\activate.bat`
- Linux/macOS: `source .venv/bin/activate`

Instale as dependências (inclui `pytest` e `requests-mock`, usados nos testes):

```bash
pip install -r requirements.txt
```

## Configuração do acesso ao LLM

O Gemini **exige uma chave de acesso**. Sem ela, o programa não chama o serviço e avisa o que fazer.

1. Gere uma chave de API gratuita em https://aistudio.google.com (opção **Get API key**).
2. Copie o arquivo de exemplo para `.env`:
   - Windows: `copy .env.example .env`
   - Linux/macOS: `cp .env.example .env`
3. Abra o `.env` e substitua `coloque_sua_chave_aqui` pela sua chave (sem aspas).

| Variável | Descrição | Valor usado |
|---|---|---|
| `LLM_BASE_URL` | Endereço base da API | `https://generativelanguage.googleapis.com/v1beta/openai/` |
| `LLM_API_PATH` | Caminho do endpoint | `/chat/completions` |
| `LLM_API_KEY` | Chave de API (**secreta**) | sua chave |
| `LLM_MODEL_NAME` | Nome do modelo | `gemini-3.1-flash-lite` |
| `LLM_TEMPERATURE` | Aleatoriedade das respostas | `0.0` |
| `LLM_MAX_TOKENS` | Tamanho máximo da resposta | `1000` |
| `LLM_TIMEOUT` | Tempo máximo de espera (segundos) | `30` |

O `.env` está no `.gitignore` e **nunca** deve ser enviado ao GitHub.
O `.env.example` contém apenas valores de exemplo, sem credenciais reais.

## Execução

Na raiz do projeto, com o ambiente virtual ativo:

```bash
python main.py
```

## Exemplos de entrada e saída

Cenário normal:

```
--- Classificador de Sentimentos ---
Digite o comentário para analisar: Adorei o atendimento, super recomendo!

Sentimento identificado: Positivo
```

```
--- Classificador de Sentimentos ---
Digite o comentário para analisar: O produto chegou na terça-feira.

Sentimento identificado: Neutro
```

```
--- Classificador de Sentimentos ---
Digite o comentário para analisar: Péssimo, demorou demais e veio quebrado.

Sentimento identificado: Negativo
```

Entrada vazia (nada é enviado ao serviço):

```
--- Classificador de Sentimentos ---
Digite o comentário para analisar:

Não foi possível concluir a análise.
O comentário está vazio. Digite um texto para ser analisado.
```

Credencial ausente:

```
--- Classificador de Sentimentos ---
Digite o comentário para analisar: Adorei o atendimento!

Não foi possível concluir a análise.
A chave de acesso (LLM_API_KEY) não foi informada. Coloque sua chave no arquivo .env.
```

Credencial inválida:

```
--- Classificador de Sentimentos ---
Digite o comentário para analisar: Adorei o atendimento!

Não foi possível concluir a análise.
O serviço recusou a chave de acesso. Confira o valor de LLM_API_KEY no arquivo .env.
```

Serviço indisponível:

```
--- Classificador de Sentimentos ---
Digite o comentário para analisar: Adorei o atendimento!

Não foi possível concluir a análise.
O serviço está indisponível no momento (erro 503). Tente novamente mais tarde.
```

Nos casos de erro, as mensagens são exibidas na saída de erros (`stderr`) e o programa termina com código 1.

## Testes

Para executar todos os testes:

```bash
python -m pytest -v
```

### Testes reais x testes simulados

| Tipo | O que é | Como executar |
|---|---|---|
| **Simulados** | Todos os arquivos em `tests/`. Usam `requests-mock` (que substitui o serviço por respostas falsas) e `monkeypatch` (que simula o teclado e o `.env`). **Nenhuma rede é usada e nenhuma chave real é necessária.** | `python -m pytest -v` |
| **Real** | Execução do programa com a chave verdadeira, chamando o Gemini de verdade. É a demonstração do funcionamento normal da aplicação. | `python main.py` |

Como o Gemini **exige autenticação**, os cenários de **credencial ausente** e
**credencial inválida** são demonstrados pelos testes **simulados**, sem enviar
chaves falsas ao serviço real. Os testes simulados provam que a aplicação reage
corretamente a cada situação; quem comprova que o serviço real responde é a
execução real.

### O que cada arquivo de teste cobre

| Arquivo | Módulo testado | Situações cobertas |
|---|---|---|
| `tests/test_entrada.py` | `src/entrada.py` | entrada válida, remoção de espaços, entrada vazia ou só com espaços |
| `tests/test_config.py` | `src/config.py` | configuração válida, **credencial ausente**, variável obrigatória ausente, valor numérico inválido |
| `tests/test_client.py` | `src/client.py` | sucesso, **credencial inválida** (401/403 e o 400 usado pelo Gemini), serviço indisponível (500/503), solicitação recusada (404 e 400 não relacionado à chave), timeout, falha de conexão, resposta que não é JSON |
| `tests/test_resposta.py` | `src/resposta.py` | resposta válida, resposta vazia, formato inesperado |
| `tests/test_main.py` | fluxo completo (`main.py`) | cenário normal e encerramento controlado em cada tipo de erro, sem traceback |

## Uso de ferramentas de IA no desenvolvimento

Usei o Claude como apoio para planejar as etapas do projeto,
entender alguns conceitos, corrigir erros e estruturar o README. A escolha do
problema, desenvolvimento do código, a execução dos testes e a validação dos resultados foram feitas por mim.

## Autor

Desenvolvido por **Lorrany Queiroz Dantas Vital**
