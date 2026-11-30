"""
Modelos de Carta e Jogador do Jogo de Cartas.

Responsável técnico: Bruno
"""

from dataclasses import dataclass
from typing import List, Optional

from src.models.exceptions import (
    BaralhoVazioError,
    CampoCheioError,
    CartaInvalidaError,
    MaoCheiaError,
)
from src.utils.balanceamento_cartas import Card, validate_card
from src.utils.data_structures import PriorityQueue, Stack


@dataclass(frozen=True)
class Carta(Card):
    """
    Extensão simples de Card (balanceamento_cartas.py) adicionando um nome único.
    Mantém 100% de compatibilidade com attack_test() e demais funções do gerador.
    """

    nome: str = "Carta"

    def resumo(self) -> str:
        return (
            f"{self.nome:16s} | ATQ={self.attack:2d} | DEF={self.defense:2d} | "
            f"VEL={self.speed:2d} | foco={self.focus}"
        )


def criar_carta_nomeada(card: Card, nome: str) -> Carta:
    """Converte uma Card gerada pelo balanceador em uma Carta identificada por nome."""
    return Carta(
        attack=card.attack,
        defense=card.defense,
        speed=card.speed,
        attack_points=card.attack_points,
        defense_points=card.defense_points,
        speed_points=card.speed_points,
        focus=card.focus,
        nome=nome,
    )


def criar_carta_validada(nome: str, ataque: int, defesa: int, velocidade: int) -> Carta:
    """Valida atributos pela regra dos 15 pontos ou dispara CartaInvalidaError."""
    balanceada, alocacoes, _ = validate_card(ataque, defesa, velocidade)
    if not balanceada:
        raise CartaInvalidaError(
            f"Carta '{nome}' inválida (ATQ={ataque}, DEF={defesa}, VEL={velocidade}): "
            "não existe alocação válida de 15 pontos internos."
        )
    pa, pd, pv = alocacoes[0]
    return Carta(
        attack=ataque,
        defense=defesa,
        speed=velocidade,
        attack_points=pa,
        defense_points=pd,
        speed_points=pv,
        focus="custom",
        nome=nome,
    )


class Jogador:
    """
    Representa um jogador e suas quatro estruturas de cartas:
    - baralho: Stack (LIFO) para compras do topo
    - mao: list limitada a 10 cartas (acesso aleatório por índice)
    - campo: PriorityQueue limitada a 5 cartas (ordenada por velocidade)
    - descarte: Stack (LIFO) para cartas derrotadas
    """

    LIMITE_MAO = 10
    LIMITE_CAMPO = 5

    def __init__(self, nome: str):
        self.nome: str = nome
        self.baralho: Stack = Stack()
        self.mao: List[Carta] = []
        self.campo: PriorityQueue = PriorityQueue(capacity=self.LIMITE_CAMPO)
        self.descarte: Stack = Stack()

    def carregar_baralho(self, cartas: List[Carta]) -> None:
        """Empilha as cartas recebidas no baralho de saque (Stack)."""
        for carta in cartas:
            self.baralho.push(carta)

    def comprar_uma_carta(self) -> Carta:
        """Compra 1 carta do topo do baralho e adiciona à mão (respeitando limite 10)."""
        if len(self.mao) >= self.LIMITE_MAO:
            raise MaoCheiaError(
                f"{self.nome} já atingiu o limite de {self.LIMITE_MAO} cartas na mão."
            )
        if self.baralho.is_empty():
            raise BaralhoVazioError(f"O baralho de {self.nome} está vazio.")

        carta = self.baralho.pop()
        self.mao.append(carta)
        return carta

    def jogar_carta_no_campo(self, indice_mao: int) -> Carta:
        """
        Remove uma carta da mão pelo índice e a insere no campo (PriorityQueue).
        A prioridade usa (velocidade, ataque, defesa) para refletir a iniciativa.
        """
        if self.campo.is_full():
            raise CampoCheioError(
                f"O campo de {self.nome} já atingiu o limite de {self.LIMITE_CAMPO} cartas."
            )
        if indice_mao < 0 or indice_mao >= len(self.mao):
            raise IndexError(f"Índice de carta inválido na mão de {self.nome}: {indice_mao}")

        carta = self.mao.pop(indice_mao)
        prioridade = (carta.speed, carta.attack, carta.defense)
        self.campo.enqueue(carta, prioridade)
        return carta

    def enviar_para_descarte(self, carta: Carta) -> None:
        """Empilha uma carta derrotada no topo da pilha de descarte (Stack)."""
        self.descarte.push(carta)

    def consultar_topo_descarte(self) -> Optional[Carta]:
        """Consulta a última carta derrotada sem removê-la da pilha."""
        if self.descarte.is_empty():
            return None
        return self.descarte.peek()

    def carta_da_frente(self) -> Optional[Carta]:
        """Retorna a carta mais rápida atualmente na frente do campo."""
        if self.campo.is_empty():
            return None
        return self.campo.peek()

    def remover_carta_da_frente(self) -> Optional[Carta]:
        """Remove a carta da frente do campo quando ela é derrotada."""
        if self.campo.is_empty():
            return None
        return self.campo.dequeue()

    def tem_cartas_no_campo(self) -> bool:
        return not self.campo.is_empty()
