# Classificador de Sentimento de Comentários
 
> Projeto desenvolvido para o programa **TrendsIA** — P0 (P0-PRIMEIRO-FLUXO-LLM), **nível Avançado**: entrega reproduzível.
 
Aplicação em Python que recebe um comentário digitado no terminal e usa o
LLM **Gemini** para classificá-lo como **Positivo**, **Neutro** ou **Negativo**.
A solução está organizada em módulos com responsabilidades separadas e trata de forma
controlada os problemas previsíveis (entrada vazia, configuração ou credencial
ausente/inválida, indisponibilidade do serviço, falha de comunicação, timeout e
resposta vazia ou inesperada). Nesta etapa final, as configurações do modelo (incluindo
a instrução do sistema) podem ser alteradas pelo `.env`, a execução gera registros
simples sem dados sensíveis, as versões utilizadas estão documentadas e o projeto
foi preparado para ser instalado e executado por outra pessoa.
 
## Problema, público e uso de um LLM
 
**Problema:** empresas e pessoas recebem muitos comentários (avaliações, mensagens de clientes, feedbacks) e ler um por um para saber se são elogios ou reclamações toma tempo.
 
**Usuário ou público:** quem precisa triar comentários rapidamente, como equipes de atendimento, estudantes e profissionais que analisam feedbacks.
 
**Entrada:** um comentário digitado no terminal.
 
**Saída:** a classificação do sentimento: Positivo, Neutro ou Negativo.
 
**Por que um LLM?** Uma lista de palavras positivas e negativas não resolve, porque o sentimento depende do contexto, da ironia e da estrutura da frase: "não foi nada ruim" é positivo, mesmo com a palavra "ruim". O LLM interpreta a frase inteira.
 
## Como a solução funciona
 
Cada etapa do fluxo fica em um módulo próprio, e `main.py` apenas chama as etapas na ordem:
 
1. **Captura da entrada** (`src/entrada.py`): o usuário digita um comentário no terminal. Entradas vazias são recusadas e nada é enviado ao serviço.
2. **Carregamento da configuração** (`src/config.py`): lê e valida as variáveis do `.env`, incluindo a instrução do sistema (prompt), que usa um texto padrão quando não é personalizada.
3. **Preparação da solicitação** (`src/requisicao.py`): monta URL, cabeçalhos e corpo. As instruções da tarefa vão na mensagem de sistema e o comentário vai na mensagem do usuário.
4. **Chamada ao modelo** (`src/client.py`): envia a requisição por `POST` à API REST do Gemini (formato "chat completions"), com a chave no cabeçalho `Authorization`, e converte falhas de autenticação, comunicação e timeout em erros compreensíveis.
5. **Tratamento da resposta** (`src/resposta.py`): extrai o texto da categoria e rejeita respostas vazias ou em formato inesperado.
6. **Apresentação do resultado** (`src/apresentacao.py`): exibe o sentimento ou, em caso de problema, uma mensagem explicando o que aconteceu.
Ao longo de todo o fluxo, `src/registro.py` grava um registro simples da execução (veja [Registros de execução](#registros-de-execução)).
 
Quando qualquer etapa falha, o programa mostra uma mensagem clara, sem exibir erro técnico
extenso (traceback) e sem expor a chave de acesso, e encerra de forma controlada.
 
## Limites do projeto
 
O que o projeto se propõe a fazer, e o que ficou fora do escopo:
 
- Analisa **um comentário por execução**, digitado no terminal. Não lê arquivos, não processa lotes e não tem interface gráfica.
- Classifica em **três categorias fixas**: Positivo, Neutro e Negativo.
- Usa **um provedor e um modelo por vez** (Gemini, configurado no `.env`).
- **Não armazena** os comentários nem os resultados: apenas exibe a classificação no terminal.
- É uma ferramenta de **apoio à triagem**, e não substitui a leitura e a decisão de uma pessoa.
## Provedor e modelo
 
- **Provedor:** Google Gemini, acessado pelo Google AI Studio.
- **Modelo:** `gemini-3.1-flash-lite`
- **Parâmetros configurados:** `temperature=0.0` (respostas mais consistentes, adequado
  a classificação), `max_tokens=1000` e `timeout=30` segundos, além da instrução do
  sistema (prompt), que tem um texto padrão no código e pode ser trocada pelo `.env`.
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
│   ├── registro.py          # registro simples da execução (sem dados sensíveis)
│   └── erros.py             # tipos de erro da aplicação
├── tests/                   # testes simulados (pytest + requests-mock)
│   ├── test_entrada.py
│   ├── test_config.py
│   ├── test_requisicao.py
│   ├── test_client.py
│   ├── test_resposta.py
│   ├── test_registro.py
│   └── test_main.py
├── logs/                    # criada ao executar o programa (ignorada pelo Git)
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```
 
## Instalação
 
Pré-requisitos: Python (versão testada: 3.15.2, veja [Versões utilizadas](#versões-utilizadas)) e Git.
 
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

### Observações importantes (Windows e PyCharm)
 
- **Execute os comandos dentro da pasta do projeto clonado** (`Lorrany_IA_P0`). Antes de copiar o `.env.example`, confira que ele aparece na listagem da pasta: `dir -Force` (PowerShell) ou `ls -a` (Linux/macOS). Se aparecer o erro "não é possível localizar o caminho ... `.env.example`", o terminal está em outra pasta: entre na pasta do projeto com `cd Lorrany_IA_P0`. No PyCharm, o terminal abre na pasta do projeto que está aberto, que pode não ser a do repositório clonado.
- **PyCharm e ambiente virtual:** o PyCharm costuma criar a pasta `.venv` sozinho ao abrir o projeto ou ao configurar o interpretador. Se o ambiente já foi criado, **não** rode `python -m venv .venv` de novo, pois isso duplica o ambiente e causa erro. Use o que já existe e vá direto para `pip install -r requirements.txt`. Para conferir, veja se a pasta `.venv` já existe e se o terminal mostra `(.venv)` no início da linha.
 
## Versões utilizadas
 
O projeto foi desenvolvido e testado com **Python 3.15.2**.
 
| Biblioteca | Versão | Para que serve |
|---|---|---|
| `requests` | 2.34.2 | chamada HTTP à API do Gemini |
| `python-dotenv` | 1.2.4 | leitura das variáveis do arquivo `.env` |
| `pytest` | 9.2.0 | execução dos testes |
| `requests-mock` | 1.12.1 | simulação das respostas do serviço nos testes |
 
As versões estão fixadas em `requirements.txt`. As demais dependências dessas
bibliotecas são instaladas automaticamente pelo `pip`.
 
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
| `LLM_SYSTEM_PROMPT` | Instrução do sistema (comportamento básico do modelo). **Opcional** | texto padrão do código |
 
O `.env` está no `.gitignore` e **nunca** deve ser enviado ao GitHub.
O `.env.example` contém apenas valores de exemplo, sem credenciais reais.
 
### Alterando as configurações sem modificar o código
 
Temperatura, limite de tokens, tempo máximo de espera e instrução do sistema são lidos do `.env`.
Para mudar o comportamento da aplicação, basta editar esse arquivo, sem alterar nenhum arquivo `.py`.
 
Para personalizar a instrução do sistema, descomente e edite a linha `LLM_SYSTEM_PROMPT` no `.env`
(o texto deve ficar em **uma única linha**, entre aspas):
 
```
LLM_SYSTEM_PROMPT="Responda apenas com a palavra TESTE."
```
 
Se a variável estiver ausente, comentada ou vazia, é usado o texto padrão do código (a
instrução de classificação em Positivo, Neutro ou Negativo).
 
## Execução
 
Na raiz do projeto, com o ambiente virtual ativo:
 
```bash
python main.py
```
 
## Registros de execução
 
Ao executar `python main.py`, o programa grava um registro simples em `logs/execucao.log`
(a pasta é criada automaticamente e está no `.gitignore`). Ele ajuda a entender o que
aconteceu em cada execução. Exemplo ilustrativo (datas e tempos variam):
 
```
2026-12-02 17:53:04,543 | INFO | Execução iniciada
2026-12-02 17:53:15,352 | INFO | Comentário recebido (32 caracteres)
2026-12-02 17:53:15,353 | INFO | Configuração carregada: modelo=gemini-3.1-flash-lite temperatura=0.0 max_tokens=1000 timeout=30.0s prompt_personalizado=False
2026-12-02 17:53:15,353 | INFO | Requisição preparada
2026-12-02 17:53:16,509 | INFO | Resposta HTTP 200 recebida em 1.16s
2026-12-02 17:53:16,512 | INFO | Resposta tratada: sentimento=Positivo
2026-12-02 17:53:16,512 | INFO | Execução concluída com sucesso
```
 
Quando há erro, a última linha registra o tipo do problema, por exemplo:
`ERROR | Execução encerrada com erro: CredencialInvalida`.
 
| O registro **contém** | O registro **não contém** |
|---|---|
| etapas da execução | chave de acesso, tokens ou credenciais |
| tamanho do comentário (nº de caracteres) | o texto do comentário digitado |
| modelo, temperatura, limite de tokens, timeout | o cabeçalho `Authorization` ou a requisição completa |
| status HTTP e tempo de resposta | o conteúdo bruto devolvido pelo modelo |
| categoria final e tipo do erro | dados pessoais |
 
O arquivo cresce a cada execução (não há rotação automática) e pode ser apagado quando não for mais necessário.
Os testes automatizados verificam que a chave, o cabeçalho e o comentário não aparecem no registro.
 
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
| `tests/test_config.py` | `src/config.py` | configuração válida, **credencial ausente**, variável obrigatória ausente, valor numérico inválido, parâmetros vindos do ambiente, prompt padrão, personalizado e vazio |
| `tests/test_requisicao.py` | `src/requisicao.py` | montagem da URL, cabeçalho de autenticação, parâmetros no corpo, instrução do sistema e comentário em mensagens separadas |
| `tests/test_client.py` | `src/client.py` | sucesso, **credencial inválida** (401/403 e o 400 usado pelo Gemini), serviço indisponível (500/503), solicitação recusada (404 e 400 não relacionado à chave), timeout, falha de conexão, resposta que não é JSON |
| `tests/test_resposta.py` | `src/resposta.py` | resposta válida, resposta vazia, formato inesperado |
| `tests/test_registro.py` | `src/registro.py` | criação da pasta e gravação do arquivo de registro |
| `tests/test_main.py` | fluxo completo (`main.py`) | cenário normal, encerramento controlado em cada tipo de erro, sem traceback, e registro sem chave, cabeçalho nem comentário |
 
## Limitações conhecidas
 
- **A resposta do modelo não é conferida contra as três categorias.** O programa só verifica se a resposta existe e não está vazia; qualquer texto devolvido é exibido. Se o modelo responder algo diferente de Positivo, Neutro ou Negativo (ou se a instrução do sistema for alterada), esse texto aparece como resultado.
- **Limite de uso do serviço (erro 429) não tem mensagem própria.** Ele aparece como "o serviço recusou a solicitação (erro 429)", que sugere revisar a configuração, quando o mais indicado é aguardar e tentar de novo. Chaves gratuitas podem ter limites de requisições.
- **A qualidade da classificação não foi medida.** Não há um conjunto de comentários para avaliar acertos. Ironia, sarcasmo e comentários ambíguos podem ser classificados de forma errada. `temperature=0.0` deixa as respostas mais consistentes, mas não garante a correção.
- **O comentário é enviado a um serviço externo (Google).** O registro de execução não guarda o texto, mas o envio ao provedor acontece. Não digite dados pessoais ou sensíveis.
- **Depende de internet, de chave de acesso válida e da disponibilidade do Gemini.**
- **Não há limite de tamanho para o comentário.** Comentários muito longos podem ser recusados pelo serviço.
- **O teste real é manual.** Os testes automatizados são simulados e não provam o comportamento do Gemini real.
- **O arquivo de registro não tem rotação** e cresce a cada execução.
- **Testado com uma única versão do Python** (3.15.2).

## Vídeo de Demonstração

[Clique aqui para assistir](https://youtu.be/MiSWdQCijOI?si=0lqS77gahZka_s40)

## Autor
 
Desenvolvido por **Lorrany Queiroz Dantas Vital**
