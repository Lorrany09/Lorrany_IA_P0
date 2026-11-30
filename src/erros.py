class ErroAplicacao(Exception):
    """Erro previsível da aplicação, com mensagem pensada para o usuário."""

class EntradaInvalida(ErroAplicacao):
    pass

class ConfiguracaoInvalida(ErroAplicacao):
    pass

class CredencialAusente(ErroAplicacao):
    pass

class CredencialInvalida(ErroAplicacao):
    pass

class ServicoIndisponivel(ErroAplicacao):
    pass

class FalhaComunicacao(ErroAplicacao):
    pass

class TempoEsgotado(ErroAplicacao):
    pass

class RespostaInvalida(ErroAplicacao):
    pass