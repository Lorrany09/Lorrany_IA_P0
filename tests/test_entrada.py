import pytest
from src.entrada import capturar_entrada
from src.erros import EntradaInvalida

def test_entrada_valida(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "Adorei o atendimento!")
    assert capturar_entrada() == "Adorei o atendimento!"

def test_remove_espacos_das_pontas(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "  adorei  ")
    assert capturar_entrada() == "adorei"

@pytest.mark.parametrize("texto", ["", "   ", "\t"])
def test_entrada_vazia_e_recusada(monkeypatch, texto):
    monkeypatch.setattr("builtins.input", lambda _: texto)
    with pytest.raises(EntradaInvalida):
        capturar_entrada()