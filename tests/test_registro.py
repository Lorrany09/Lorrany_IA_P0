import pytest
from src.registro import configurar_registro, logger

@pytest.fixture
def logger_restaurado():
    handlers = list(logger.handlers)
    nivel = logger.level
    yield
    for handler in list(logger.handlers):
        if handler not in handlers:
            handler.close()
            logger.removeHandler(handler)
    logger.setLevel(nivel)

def test_configurar_registro_cria_a_pasta_e_grava_o_arquivo(tmp_path, logger_restaurado):
    arquivo = tmp_path / "logs" / "execucao.log"

    configurar_registro(str(arquivo))
    logger.info("Execução iniciada")

    assert arquivo.exists()
    conteudo = arquivo.read_text(encoding="utf-8")
    assert "INFO" in conteudo
    assert "Execução iniciada" in conteudo