import sys
from src.apresentacao import exibir_erro, exibir_resultado, exibir_titulo
from src.client import chamar_modelo
from src.config import carregar_variaveis
from src.entrada import capturar_entrada
from src.erros import ErroAplicacao
from src.requisicao import montar_requisicao
from src.resposta import tratar_resposta

def executar() -> None:
    exibir_titulo()
    comentario = capturar_entrada()
    config = carregar_variaveis()
    requisicao = montar_requisicao(config, comentario)
    dados = chamar_modelo(requisicao, config["timeout"])
    sentimento = tratar_resposta(dados)
    exibir_resultado(sentimento)

def main() -> int:
    try:
        executar()
    except ErroAplicacao as erro:
        exibir_erro(erro)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())