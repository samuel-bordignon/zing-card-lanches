"""
Exceções personalizadas do domínio do Jogo de Cartas (Aula 5).

Responsável técnico: Bruno
"""


class JogoCartasError(Exception):
    """Classe base para erros de regra de negócio do jogo."""


class MaoCheiaError(JogoCartasError):
    """Disparada quando o jogador tenta comprar carta já com 10 cartas na mão."""


class BaralhoVazioError(JogoCartasError):
    """Disparada quando o jogador tenta comprar de um baralho vazio."""


class CampoCheioError(JogoCartasError):
    """Disparada quando o jogador tenta colocar mais de 5 cartas no campo."""


class CartaInvalidaError(JogoCartasError):
    """Disparada quando uma carta viola a regra dos 15 pontos internos."""
