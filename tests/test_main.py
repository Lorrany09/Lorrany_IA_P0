import pytest
import requests
from main import main

URL = "https://exemplo.com/v1/chat/completions"
CHAVE_FALSA = "chave-falsa-de-teste"

@pytest.fixture(autouse=True)
def ambiente_isolado(monkeypatch):
    monkeypatch.setattr("src.config.load_dotenv", lambda *args, **kwargs: None)
    monkeypatch.setenv("LLM_BASE_URL", "https://exemplo.com/v1/")
    monkeypatch.setenv("LLM_API_PATH", "/chat/completions")
    monkeypatch.setenv("LLM_MODEL_NAME", "modelo-de-teste")
    monkeypatch.setenv("LLM_API_KEY", CHAVE_FALSA)
    monkeypatch.setenv("LLM_TEMPERATURE", "0.0")
    monkeypatch.setenv("LLM_MAX_TOKENS", "1000")
    monkeypatch.setenv("LLM_TIMEOUT", "30")
    monkeypatch.setattr("builtins.input", lambda _: "Adorei o atendimento!")

def _resposta_do_modelo(texto):
    return {"choices": [{"message": {"content": texto}}]}

def test_cenario_normal(requests_mock, capsys):
    requests_mock.post(URL, json=_resposta_do_modelo("Positivo"))

    assert main() == 0

    saida = capsys.readouterr()
    assert "Sentimento identificado: Positivo" in saida.out
    assert saida.err == ""

def test_entrada_vazia_nao_chama_o_servico(monkeypatch, requests_mock, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "   ")

    assert main() == 1

    assert "vazio" in capsys.readouterr().err
    assert not requests_mock.called

def test_credencial_ausente(monkeypatch, requests_mock, capsys):
    monkeypatch.delenv("LLM_API_KEY")

    assert main() == 1

    erro = capsys.readouterr().err
    assert "LLM_API_KEY" in erro
    assert "Traceback" not in erro
    assert not requests_mock.called

def test_credencial_invalida(requests_mock, capsys):
    requests_mock.post(URL, status_code=401)

    assert main() == 1

    saida = capsys.readouterr()
    assert "recusou a chave" in saida.err
    assert "Traceback" not in saida.err
    assert CHAVE_FALSA not in saida.out + saida.err

def test_servico_indisponivel(requests_mock, capsys):
    requests_mock.post(URL, status_code=503)

    assert main() == 1

    assert "indisponível" in capsys.readouterr().err

def test_timeout(requests_mock, capsys):
    requests_mock.post(URL, exc=requests.exceptions.ReadTimeout)

    assert main() == 1

    assert "não respondeu" in capsys.readouterr().err

def test_resposta_vazia(requests_mock, capsys):
    requests_mock.post(URL, json=_resposta_do_modelo(""))

    assert main() == 1

    assert "vazia" in capsys.readouterr().err

def test_resposta_em_formato_inesperado(requests_mock, capsys):
    requests_mock.post(URL, json={"foo": "bar"})

    assert main() == 1

    assert "formato inesperado" in capsys.readouterr().err