import pytest
import requests
from src.client import chamar_modelo
from src.erros import (
    CredencialInvalida,
    FalhaComunicacao,
    RespostaInvalida,
    ServicoIndisponivel,
    TempoEsgotado,
)

URL = "https://exemplo.com/v1/chat/completions"
CHAVE_FALSA = "chave-falsa-de-teste"
REQUISICAO = {
    "url": URL,
    "headers": {"Authorization": f"Bearer {CHAVE_FALSA}"},
    "json": {"model": "modelo-de-teste", "messages": []},
}

def test_sucesso_devolve_o_json(requests_mock):
    requests_mock.post(URL, json={"choices": []})
    assert chamar_modelo(REQUISICAO, timeout=5) == {"choices": []}

@pytest.mark.parametrize("status", [401, 403])
def test_credencial_invalida(requests_mock, status):
    requests_mock.post(URL, status_code=status)
    with pytest.raises(CredencialInvalida) as erro:
        chamar_modelo(REQUISICAO, timeout=5)
    assert CHAVE_FALSA not in str(erro.value)

@pytest.mark.parametrize("status", [500, 503])
def test_servico_indisponivel(requests_mock, status):
    requests_mock.post(URL, status_code=status)
    with pytest.raises(ServicoIndisponivel):
        chamar_modelo(REQUISICAO, timeout=5)

def test_solicitacao_recusada(requests_mock):
    requests_mock.post(URL, status_code=404)
    with pytest.raises(FalhaComunicacao):
        chamar_modelo(REQUISICAO, timeout=5)

def test_timeout(requests_mock):
    requests_mock.post(URL, exc=requests.exceptions.ReadTimeout)
    with pytest.raises(TempoEsgotado):
        chamar_modelo(REQUISICAO, timeout=5)

def test_falha_de_conexao(requests_mock):
    requests_mock.post(URL, exc=requests.exceptions.ConnectionError)
    with pytest.raises(FalhaComunicacao):
        chamar_modelo(REQUISICAO, timeout=5)

def test_resposta_que_nao_e_json(requests_mock):
    requests_mock.post(URL, text="<html>erro</html>")
    with pytest.raises(RespostaInvalida):
        chamar_modelo(REQUISICAO, timeout=5)