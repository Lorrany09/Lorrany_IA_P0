import pytest
from src.config import carregar_variaveis
from src.erros import ConfiguracaoInvalida, CredencialAusente

@pytest.fixture(autouse=True)
def ambiente_isolado(monkeypatch):
    monkeypatch.setattr("src.config.load_dotenv", lambda *args, **kwargs: None)
    monkeypatch.setenv("LLM_BASE_URL", "https://exemplo.com/v1/")
    monkeypatch.setenv("LLM_API_PATH", "/chat/completions")
    monkeypatch.setenv("LLM_MODEL_NAME", "modelo-de-teste")
    monkeypatch.setenv("LLM_API_KEY", "chave-falsa-de-teste")
    monkeypatch.setenv("LLM_TEMPERATURE", "0.0")
    monkeypatch.setenv("LLM_MAX_TOKENS", "1000")
    monkeypatch.setenv("LLM_TIMEOUT", "30")

def test_configuracao_valida():
    config = carregar_variaveis()
    assert config["modelo"] == "modelo-de-teste"
    assert config["timeout"] == 30.0
    assert config["maximo_token"] == 1000

def test_credencial_ausente(monkeypatch):
    monkeypatch.delenv("LLM_API_KEY")
    with pytest.raises(CredencialAusente):
        carregar_variaveis()

def test_credencial_so_com_espacos(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "   ")
    with pytest.raises(CredencialAusente):
        carregar_variaveis()

def test_variavel_obrigatoria_ausente(monkeypatch):
    monkeypatch.delenv("LLM_BASE_URL")
    with pytest.raises(ConfiguracaoInvalida, match="LLM_BASE_URL"):
        carregar_variaveis()

def test_varias_variaveis_ausentes_aparecem_juntas(monkeypatch):
    monkeypatch.delenv("LLM_BASE_URL")
    monkeypatch.delenv("LLM_MODEL_NAME")
    with pytest.raises(ConfiguracaoInvalida) as erro:
        carregar_variaveis()
    assert "LLM_BASE_URL" in str(erro.value)
    assert "LLM_MODEL_NAME" in str(erro.value)

def test_numero_invalido(monkeypatch):
    monkeypatch.setenv("LLM_TIMEOUT", "abc")
    with pytest.raises(ConfiguracaoInvalida, match="LLM_TIMEOUT"):
        carregar_variaveis()