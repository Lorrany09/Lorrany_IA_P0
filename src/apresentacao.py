import sys
from src.erros import ErroAplicacao

def exibir_titulo() -> None:
    print("--- Classificador de Sentimentos ---")

def exibir_resultado(sentimento: str) -> None:
    print(f"\nSentimento identificado: {sentimento}")

def exibir_erro(erro: ErroAplicacao) -> None:
    print(f"\nNão foi possível concluir a análise.\n{erro}", file=sys.stderr)