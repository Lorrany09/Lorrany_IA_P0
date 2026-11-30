from src.erros import RespostaInvalida

def tratar_resposta(dados: dict) -> str:
    try:
        texto = dados["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        raise RespostaInvalida(
            "A resposta do serviço veio em um formato inesperado. "
            "Verifique LLM_API_PATH e LLM_MODEL_NAME no arquivo .env."
        ) from None

    if not isinstance(texto, str) or not texto.strip():
        raise RespostaInvalida(
            "O modelo devolveu uma resposta vazia. "
            "Tente novamente ou aumente LLM_MAX_TOKENS no arquivo .env."
        )

    return texto.strip()