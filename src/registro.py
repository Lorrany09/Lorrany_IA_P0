import logging
import os

ARQUIVO_LOG = os.path.join("logs", "execucao.log")

logger = logging.getLogger("classificador")
logger.addHandler(logging.NullHandler())


def configurar_registro(arquivo: str = ARQUIVO_LOG) -> None:
    os.makedirs(os.path.dirname(arquivo), exist_ok=True)
    handler = logging.FileHandler(arquivo, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)