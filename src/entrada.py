from src.erros import EntradaInvalida

def capturar_entrada() -> str:
    texto = input("Digite o comentário para analisar: ").strip()
    if not texto:
        raise EntradaInvalida(
            "O comentário está vazio. Digite um texto para ser analisado."
        )
    return texto