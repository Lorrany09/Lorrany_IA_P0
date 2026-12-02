import time
import requests
from src.registro import logger
from src.erros import (
    CredencialInvalida,
    FalhaComunicacao,
    RespostaInvalida,
    ServicoIndisponivel,
    TempoEsgotado,
)

def _chave_recusada(resposta) -> bool:
    if resposta.status_code != 400:
        return False
    texto = resposta.text.lower()
    return "auth key" in texto or "api key" in texto

def chamar_modelo(requisicao: dict, timeout: float) -> dict:
    inicio = time.monotonic()
    try:
        resposta = requests.post(
            requisicao["url"],
            headers=requisicao["headers"],
            json=requisicao["json"],
            timeout=timeout,
        )
    except requests.exceptions.Timeout:
        raise TempoEsgotado(
            f"O serviço não respondeu em {timeout:g} segundos. "
            "Tente novamente ou aumente LLM_TIMEOUT no arquivo .env."
        ) from None
    except requests.exceptions.RequestException:
        raise FalhaComunicacao(
            "Não foi possível se comunicar com o serviço. "
            "Verifique sua conexão com a internet e o valor de LLM_BASE_URL."
        ) from None

    logger.info("Resposta HTTP %s recebida em %.2fs", resposta.status_code, time.monotonic() - inicio)

    if resposta.status_code in (401, 403) or _chave_recusada(resposta):
        raise CredencialInvalida(
            "O serviço recusou a chave de acesso. "
            "Confira o valor de LLM_API_KEY no arquivo .env."
        )
    if resposta.status_code >= 500:
        raise ServicoIndisponivel(
            f"O serviço está indisponível no momento (erro {resposta.status_code}). "
            "Tente novamente mais tarde."
        )
    if resposta.status_code >= 400:
        raise FalhaComunicacao(
            f"O serviço recusou a solicitação (erro {resposta.status_code}). "
            "Verifique LLM_BASE_URL, LLM_API_PATH e LLM_MODEL_NAME."
        )
    try:
        return resposta.json()
    except ValueError:
        raise RespostaInvalida(
            "O serviço respondeu com um conteúdo que não está no formato esperado."
        ) from None