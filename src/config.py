import os
from dotenv import find_dotenv, load_dotenv
from src.erros import ConfiguracaoInvalida

def _ler_numero(nome: str, padrao: str, tipo):
    valor = os.getenv(nome, "").strip() or padrao
    try:
        return tipo(valor)
    except ValueError:
        if tipo is int and _eh_decimal(valor):
            raise ConfiguracaoInvalida(
                f"A variável {nome} deve ser um número inteiro, "
                f"mas recebeu o decimal '{valor}'. Corrija o valor no arquivo .env."
            ) from None
        raise ConfiguracaoInvalida(
            f"A variável {nome} deve ser um número do tipo {tipo.__name__}, "
            f"mas recebeu '{valor}'. Corrija o valor no arquivo .env."
        ) from None

def _eh_decimal(texto: str) -> bool:
    try:
        float(texto)
        return True
    except ValueError:
        return False