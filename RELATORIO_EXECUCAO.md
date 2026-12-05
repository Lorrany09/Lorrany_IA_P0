# Relatório de Execução — P0 (TrendsIA)
 
## Evolução por nível
 
**Básico — primeiro fluxo funcional (tag `p0-basico`).**
Programa em Python que lê um comentário no terminal, envia ao Gemini por `POST` (biblioteca `requests`, API no formato "chat completions") e exibe a categoria: Positivo, Neutro ou Negativo. URL, chave, modelo e parâmetros ficam no `.env` (lido com `python-dotenv`), fora do código; o repositório inclui `.env.example`, `.gitignore`, `requirements.txt` e README. Era um fluxo simples, sem tratamento de erros: qualquer falha terminava com o erro técnico do `requests`.
 
**Intermediário — organização e tratamento de erros (tag `p0-intermediario`).**
O código foi dividido em módulos com uma responsabilidade cada (entrada, configuração, preparação da solicitação, chamada ao modelo, tratamento da resposta, apresentação e erros). Passou a recusar entrada vazia e a tratar configuração ausente ou inválida, credencial ausente e inválida, serviço indisponível, falha de comunicação, timeout e resposta vazia ou inesperada, sempre com mensagem compreensível, sem traceback e sem expor a chave. Foram criados testes simulados com `pytest` e `requests-mock`, e o README passou a distinguir testes reais de simulados.
 
**Avançado — entrega reproduzível.**
A instrução do sistema (prompt) passou a ser configurável pelo `.env` (`LLM_SYSTEM_PROMPT`), junto com temperatura, limite de tokens e timeout, sem alterar o código. A execução gera um registro simples em `logs/execucao.log`, sem chave, cabeçalhos, texto do comentário nem dados pessoais. As versões foram documentadas (Python 3.15.2) e fixadas em `requirements.txt`. Foram acrescentados testes da preparação da solicitação, do registro e da configuração, e o README ganhou as seções de limites e limitações.
 
## Decisões principais
 
| # | Decisão tomada | Alternativa considerada | Justificativa |
|---|---|---|---|
| 1 | Chamar a API do Gemini por HTTP com `requests`, usando o endpoint compatível com o formato OpenAI | SDK oficial `google-genai` | Dá controle total sobre a requisição e sobre cada tipo de falha (status, timeout, conexão), mantém poucas dependências e permite trocar de provedor compatível só pelo `.env`. |
| 2 | Criar exceções próprias (`ErroAplicacao` e subclasses) e tratá-las em um único ponto, o `main` | `try/except` em cada etapa, ou capturar `Exception` de forma genérica | Cada situação do enunciado vira um tipo distinto, com mensagem própria. Capturar só os erros previstos evita esconder bugs reais. |
| 3 | Prompt configurável por `LLM_SYSTEM_PROMPT`, com o texto padrão mantido no código | Deixar o prompt fixo no código, ou exigi-lo no `.env` | O comportamento básico muda sem editar o código, e quem não configura nada continua com um programa funcionando. |
| 4 | O registro guarda apenas metadados (etapas, tamanho do comentário, modelo, status HTTP, tempo, tipo de erro) | Registrar o comentário e a resposta completos para facilitar a depuração | O comentário pode conter dados pessoais e as requisições contêm a chave. Metadados já bastam para entender a execução. |
| 5 | Demonstrar credencial ausente e inválida com testes simulados (`requests-mock` e `monkeypatch`) | Testes reais enviando chaves falsas ao Gemini | O Gemini exige autenticação. Os testes simulados são repetíveis, não usam rede nem chave real e não enviam credenciais falsas ao serviço. |
 
## Testes e resultados
 
Os testes automatizados são executados com `python -m pytest -v`. Os testes reais foram feitos manualmente, com `python main.py` e a chave verdadeira.
 
| Teste | Entrada ou situação | Resultado esperado | Resultado obtido |
|---|---|---|---|
| Real: execução normal | Comentário digitado, chave válida | Categoria exibida e execução registrada no log | Funcionou; o log registrou a sequência completa, até "Execução concluída com sucesso" |
| Real: prompt personalizado | `LLM_SYSTEM_PROMPT="Responda apenas com a palavra TESTE."` no `.env` | Resposta segue a nova instrução, sem editar o código | Funcionou |
| Real: chave inválida | `LLM_API_KEY` incorreta | Erro tratado, sem traceback, registrado no log | O log registrou "Execução encerrada com erro: CredencialInvalida" |
| Real: variável numérica inválida ou vazia | `LLM_MAX_TOKENS=abc`, `LLM_MAX_TOKENS=1000.5` e `LLM_TIMEOUT=` (vazio) | Mensagem com o tipo esperado (ou "decimal" em campo inteiro); variável vazia usa o padrão | Funcionou como esperado (verificação manual, sem teste automatizado) |
| Real: Validação em ambiente limpo | Outra pessoa clonou o repositório em outro computador (Windows, PowerShell, PyCharm) e seguiu só o README | Instalar, configurar e executar sem ajuda | Funcionou; dois pontos de atenção (ambiente .venv duplicado pelo PyCharm e .env.example não encontrado por estar fora da pasta do projeto) foram registrados como observações no README |
| Simulado: entrada vazia | Texto vazio ou só com espaços | `EntradaInvalida`, sem chamar o serviço | Passou |
| Simulado: credencial ausente | `LLM_API_KEY` ausente ou só com espaços | `CredencialAusente` | Passou |
| Simulado: configuração inválida | Variável obrigatória ausente; `LLM_TIMEOUT=abc` | `ConfiguracaoInvalida`, citando a variável | Passou |
| Simulado: credencial inválida | Resposta 401 ou 403 | `CredencialInvalida`, mensagem sem a chave | Passou |
| Simulado: serviço indisponível | Resposta 500 ou 503 | `ServicoIndisponivel` | Passou |
| Simulado: timeout | Exceção de tempo esgotado | `TempoEsgotado` | Passou |
| Simulado: falha de comunicação | Exceção de conexão | `FalhaComunicacao` | Passou |
| Simulado: resposta inválida | Conteúdo vazio, ou JSON sem `choices` | `RespostaInvalida` (vazia / formato inesperado) | Passou |
| Simulado: fluxo normal | Resposta simulada "Positivo" | `main()` devolve 0 e exibe "Sentimento identificado: Positivo" | Passou |
| Simulado: registro sem segredos | Execução com sucesso e com erro 401 | Chave, "Bearer" e texto do comentário não aparecem no log | Passou |
| Simulado: preparação da solicitação | Barras duplicadas na URL; prompt e comentário | URL correta; prompt na mensagem de sistema e comentário na do usuário | Passou |
 
## Falhas e limitações
 
**Falha 1 — Código morto e mensagem enganosa na leitura de variáveis numéricas (`_ler_numero`)**
- **O que aconteceu:** a função `_ler_numero`, do `config.py`, tinha um bloco `except TypeError` que nunca era alcançado: `os.getenv` devolve texto, e converter um texto inválido (`int("abc")`) lança `ValueError`, e não `TypeError`. Esse bloco ainda tinha dois defeitos: chamava `str(tipo)` sem guardar o resultado (a linha não fazia nada) e usava `{tipo}` na mensagem, que mostraria `<class 'int'>` em vez de `int`. No caminho que de fato executava (`ValueError`), qualquer valor inválido gerava a mesma mensagem, "deve ser um número", sem informar o tipo esperado, fosse um texto (`abc`) ou um valor booleano (`True`, que no `.env` é apenas o texto "True"). Com `LLM_MAX_TOKENS=1000.5`, a mensagem chegava a dizer que 1000.5 não era um número, o que confunde. Além disso, uma variável presente mas vazia (`LLM_TIMEOUT=`) gerava erro, em vez de usar o valor padrão.
- **Como foi identificada:** em testes manuais, ao colocar um texto e um valor booleano em uma variável que deveria ser inteira, percebi que os dois casos caíam na mesma mensagem genérica, que não dizia qual tipo era esperado.
- **Como foi tratada:** removi o bloco `TypeError`, que era inalcançável. A mensagem do `ValueError` passou a incluir o tipo com `tipo.__name__` (ex.: "deve ser um número do tipo int"). Um decimal em campo inteiro ganhou mensagem própria ("deve ser um número inteiro, mas recebeu o decimal '1000.5'"), com a função auxiliar `_eh_decimal`. E variável vazia ou só com espaços passou a usar o valor padrão (`os.getenv(nome, "").strip() or padrao`). A correção foi verificada manualmente.
- **Por que permanece:** o problema da mensagem não permanece. Mas a validação continua conferindo apenas o tipo, e não a faixa: valores como `0` ou negativos são aceitos. E, como a verificação foi manual, o tratamento de variável vazia e de decimal em campo inteiro não tem teste automatizado (o teste simulado existente cobre só texto não numérico).
 
**Falha 2 — Tratamento de erros fora do alcance dos testes**
- **O que aconteceu:** no `main.py`, o `try/except` que captura os erros da aplicação estava dentro de `if __name__ == "__main__"`. Esse bloco só roda quando o arquivo é executado, nunca quando o `pytest` o importa. Assim, era possível testar que cada etapa lança o erro, mas não que o programa exibe a mensagem e encerra de forma controlada, que é o que o enunciado pede.
- **Como foi identificada:** ao planejar o teste do fluxo completo (`tests/test_main.py`).
- **Como foi tratada:** o tratamento foi movido para uma função `main()`, que devolve o código de saída (0 em sucesso, 1 em erro), e o bloco `__main__` passou a chamar `sys.exit(main())`. O `test_main.py` confere o código de saída, a mensagem exibida e a ausência de traceback.
- **Por que permanece:** não permanece como erro. Fica a lição de manter a lógica fora do bloco `__main__` para poder testá-la.
 
### Limitações conhecidas
 
- **A resposta do modelo não é conferida contra as três categorias.** O programa só verifica se a resposta existe e não está vazia; qualquer texto devolvido é exibido. Permanece porque o enunciado pede tratar resposta vazia ou em formato inesperado, o que o código cumpre.
- **Limite de uso do serviço (erro 429) sem mensagem própria.** Cai no erro genérico de solicitação, cuja orientação (revisar a configuração) não ajuda; o correto seria aguardar e tentar de novo. Chaves gratuitas podem ter limite de requisições.
- **A detecção de chave inválida pelo status 400 depende do texto da mensagem do serviço** ("api key" ou "auth key"). Se o provedor mudar esse texto, a chave inválida volta a aparecer como erro genérico.
- **A qualidade da classificação não foi medida.** Não há conjunto de comentários de referência. Ironia, sarcasmo e comentários ambíguos podem ser classificados de forma errada; `temperature=0.0` deixa as respostas mais consistentes, mas não garante acerto.
- **O comentário é enviado a um serviço externo (Google).** O registro de execução não guarda o texto, mas o envio ao provedor acontece. Não se deve digitar dados pessoais ou sensíveis.
- **O teste real é manual.** Os testes automatizados são simulados e não provam o comportamento do Gemini real.
- **Outras:** depende de internet, de chave válida e da disponibilidade do Gemini; não há limite de tamanho para o comentário; o arquivo de registro não tem rotação e cresce a cada execução; foi testado com uma única versão do Python (3.15.2).

## Uso de IA no desenvolvimento
 
**Ferramenta:** Claude (Anthropic).
 
| Tarefa delegada | Resultado aproveitado | Correções ou alterações realizadas | Forma de verificação |
|---|---|---|---|
| Básico: planejar as etapas e estruturar o README | Roteiro de trabalho e organização do README | O código do Básico foi escrito por mim | Execução do programa e conferência do README |
| Intermediário: organizar o código em módulos, tratar erros e escrever testes | Divisão em módulos, exceções próprias, tratamento de erros e testes | A primeira versão trouxe itens além do enunciado, não usou `pytest` nem `requests-mock` e apontou uma mudança de `max_tokens` que não existia. Analisei o resultado obtido e consertei as falhas existentes | `python -m pytest -v` e execuções manuais com a chave real |
| Intermediário: ajustar o fluxo para ser testável | `main()` com o tratamento de erros, devolvendo o código de saída | O `try/except` estava dentro do `if __name__ == "__main__"`, onde o pytest não alcança; foi movido para a função `main()` | Teste do fluxo completo (`test_main.py`) |
| Avançado: registros e testes novos | módulo `registro.py` e testes de "log sem segredos" | O registro guarda só metadados. Uma conclusão errada sobre o status HTTP da chave inválida foi corrigida | Testes automatizados, leitura do `logs/execucao.log` |

- O README da tag p0-intermediario descrevia o uso de IA só do Básico, ficando desatualizado. O uso de IA passou a ser registrado apenas neste relatório.
 
## Reflexão final
 
**Principal aprendizado:** separar o programa em etapas com uma responsabilidade cada tornou os erros mais fáceis de tratar e de testar. Aprendi também que prever as falhas (credencial, rede, timeout, resposta) é parte do funcionamento da aplicação, e que o registro e as mensagens precisam ser úteis sem expor segredos.
 
**Competência mais desenvolvida:** C03, tratar respostas e falhas sem expor informações sensíveis, demonstrada por testes simulados e pelos testes de registro.
 
**Ponto a aprimorar:** validar a resposta do modelo contra as três categorias, tratar o limite de uso (429) com mensagem própria e avaliar a qualidade da classificação com um conjunto de comentários de referência.