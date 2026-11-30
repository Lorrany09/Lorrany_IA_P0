import pytest
from src.erros import RespostaInvalida
from src.resposta import tratar_resposta

def _resposta(conteudo):
    return {"choices": [{"message": {"content": conteudo}}]}

def test_resposta_valida_e_limpa():
    assert tratar_resposta(_resposta(" Positivo\n")) == "Positivo"

@pytest.mark.parametrize("conteudo", ["", "   ", None])
def test_resposta_vazia(conteudo):
    with pytest.raises(RespostaInvalida, match="vazia"):
        tratar_resposta(_resposta(conteudo))

@pytest.mark.parametrize(
    "dados",
    [{}, {"choices": []}, {"choices": [{}]}, [], None],
)
def test_formato_inesperado(dados):
    with pytest.raises(RespostaInvalida, match="formato inesperado"):
        tratar_resposta(dados)