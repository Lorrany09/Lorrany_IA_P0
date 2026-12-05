import sys
from src.apresentacao import exibir_erro, exibir_resultado, exibir_titulo
from src.client import chamar_modelo
from src.config import PROMPT_PADRAO, carregar_variaveis
from src.entrada import capturar_entrada
from src.erros import ErroAplicacao
from src.registro import configurar_registro, logger
from src.requisicao import montar_requisicao
from src.resposta import tratar_resposta

def executar() -> None:
    logger.info("Execução iniciada")
    exibir_titulo()
    comentario = capturar_entrada()
    logger.info("Comentário recebido (%d caracteres)", len(comentario))
    config = carregar_variaveis()
    logger.info(
        "Configuração carregada: modelo=%s temperatura=%s max_tokens=%s timeout=%ss prompt_personalizado=%s",
        config["modelo"],
        config["temperatura"],
        config["maximo_token"],
        config["timeout"],
        config["prompt"] != PROMPT_PADRAO,
    )
    requisicao = montar_requisicao(config, comentario)
    logger.info("Requisição preparada")
    dados = chamar_modelo(requisicao, config["timeout"])
    sentimento = tratar_resposta(dados)
    logger.info("Resposta tratada: sentimento=%s", sentimento)
    exibir_resultado(sentimento)
    logger.info("Execução concluída com sucesso")

def main() -> int:
    try:
        executar()
    except ErroAplicacao as erro:
        logger.error("Execução encerrada com erro: %s", type(erro).__name__)
        exibir_erro(erro)
        return 1
    return 0

if __name__ == "__main__":
    configurar_registro()
    sys.exit(main())