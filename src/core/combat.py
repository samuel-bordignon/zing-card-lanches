"""
Motor de combate, iniciativa e operações recursivas do Jogo de Cartas.

Responsável técnico: Samuel
Regras implementadas (conforme aula_jogo_cartas_estruturas_dados_v2.pdf):
- Iniciativa: maior VEL -> empate resolvido por sorteio (50/50).
- Ataque: ataque_final = ATQ + d4 + d4 (via attack_test de balanceamento_cartas.py).
- Críticos: 1+1 sempre erra; 4+4 sempre acerta.
- Recursividade #1: resolver_duelo_recursivo (troca de contra-ataques até acerto).
- Recursividade #2: comprar_cartas_recursivo (compra de N cartas até atingir limite/vazio).
"""

from random import randint
from typing import List, Optional, Tuple

from src.models.exceptions import BaralhoVazioError, MaoCheiaError
from src.models.player import Carta, Jogador
from src.utils.balanceamento_cartas import attack_test
from src.utils.data_structures import Stack


def definir_iniciativa(
    jogador_1: Jogador,
    carta_1: Carta,
    jogador_2: Jogador,
    carta_2: Carta,
) -> Tuple[Jogador, Carta, Jogador, Carta, str]:
    """
    Define quem inicia atacando no confronto entre as duas cartas da frente.
    Critério:
      1. Maior velocidade
      2. Empate -> sorteio (50/50)
    """
    if carta_1.speed > carta_2.speed:
        return jogador_1, carta_1, jogador_2, carta_2, "maior velocidade"
    if carta_2.speed > carta_1.speed:
        return jogador_2, carta_2, jogador_1, carta_1, "maior velocidade"

    sorteio = randint(0, 1)
    if sorteio == 0:
        return jogador_1, carta_1, jogador_2, carta_2, "sorteio"
    return jogador_2, carta_2, jogador_1, carta_1, "sorteio"


def comprar_cartas_recursivo(
    jogador: Jogador,
    quantidade: int,
    compradas: Optional[List[Carta]] = None,
) -> List[Carta]:
    """
    Recursividade #1: compra 'quantidade' cartas do baralho para a mão do jogador.

    Caso-base:
      - quantidade <= 0; OU
      - mão já atingiu o limite de 10 cartas; OU
      - baralho está vazio.
    Passo recursivo:
      - compra 1 carta do topo da Stack e chama novamente com (quantidade - 1).
    """
    if compradas is None:
        compradas = []

    # Caso-base
    if (
        quantidade <= 0
        or len(jogador.mao) >= jogador.LIMITE_MAO
        or jogador.baralho.is_empty()
    ):
        return compradas

    try:
        carta = jogador.comprar_uma_carta()
        compradas.append(carta)
    except (MaoCheiaError, BaralhoVazioError):
        return compradas

    # Passo recursivo: reduz o problema em 1 carta por chamada
    return comprar_cartas_recursivo(jogador, quantidade - 1, compradas)


def resolver_duelo_recursivo(
    atacante_jog: Jogador,
    carta_atacante: Carta,
    defensor_jog: Jogador,
    carta_defensora: Carta,
    eventos: Optional[List[str]] = None,
    limite_profundidade: int = 50,
) -> Tuple[Jogador, Carta, Jogador, Carta, List[str]]:
    """
    Recursividade #2: resolve um confronto individual entre duas cartas.

    Cada chamada executa 1 ataque (2d4).
    Caso-base 1:
      - resultado.hit é True (acerto normal ou crítico 4+4) -> defensor derrotado.
    Caso-base 2 (trava de segurança):
      - limite_profundidade <= 1 -> evita RecursionError em sequências extremas de erros.
    Passo recursivo:
      - em caso de erro (ou erro crítico 1+1), atacante e defensor trocam de papel
        e a função chama a si mesma imediatamente.
    """
    if eventos is None:
        eventos = []

    resultado = attack_test(carta_atacante, carta_defensora)
    eventos.append(
        f"  [{atacante_jog.nome}] {carta_atacante.nome} (ATQ {carta_atacante.attack}) "
        f"ataca [{defensor_jog.nome}] {carta_defensora.nome} (DEF {carta_defensora.defense}) "
        f"-> {resultado}"
    )

    # Caso-base 1: o golpe acertou e destruiu a carta defensora
    if resultado.hit:
        return atacante_jog, carta_atacante, defensor_jog, carta_defensora, eventos

    # Caso-base 2: trava de segurança contra estouro de pilha
    if limite_profundidade <= 1:
        eventos.append("  [Limite de trocas atingido] Vitória por desempate de ataque.")
        if carta_atacante.attack >= carta_defensora.attack:
            return atacante_jog, carta_atacante, defensor_jog, carta_defensora, eventos
        return defensor_jog, carta_defensora, atacante_jog, carta_atacante, eventos

    # Passo recursivo: erro -> defensor contra-ataca imediatamente
    return resolver_duelo_recursivo(
        defensor_jog,
        carta_defensora,
        atacante_jog,
        carta_atacante,
        eventos,
        limite_profundidade - 1,
    )


def executar_combate_campos(
    jogador_1: Jogador,
    jogador_2: Jogador,
    historico: Stack,
) -> Tuple[Jogador, List[str]]:
    """
    Executa confrontos sucessivos entre as cartas da frente dos campos de batalha
    até que um dos jogadores fique sem cartas no campo.
    """
    relatorio: List[str] = []
    numero_duelo = 1

    while jogador_1.tem_cartas_no_campo() and jogador_2.tem_cartas_no_campo():
        carta_1 = jogador_1.carta_da_frente()
        carta_2 = jogador_2.carta_da_frente()

        atacante, c_atq, defensor, c_def, motivo = definir_iniciativa(
            jogador_1, carta_1, jogador_2, carta_2
        )

        cabecalho = (
            f"\nDuelo #{numero_duelo}: {jogador_1.nome} ({carta_1.nome}, VEL {carta_1.speed}) "
            f"vs {jogador_2.nome} ({carta_2.nome}, VEL {carta_2.speed}) "
            f"| Iniciativa: {atacante.nome} ({motivo})"
        )
        relatorio.append(cabecalho)

        vencedor_jog, carta_vencedora, perdedor_jog, carta_derrotada, eventos = (
            resolver_duelo_recursivo(atacante, c_atq, defensor, c_def)
        )
        relatorio.extend(eventos)

        # Remove a carta derrotada da frente do campo do perdedor e envia para o descarte (Stack)
        removida = perdedor_jog.remover_carta_da_frente()
        if removida is not None:
            perdedor_jog.enviar_para_descarte(removida)

        resumo_duelo = (
            f"Duelo #{numero_duelo}: {vencedor_jog.nome} ({carta_vencedora.nome}) "
            f"derrotou {perdedor_jog.nome} ({carta_derrotada.nome})."
        )
        historico.push(resumo_duelo)
        relatorio.append(f"  => {resumo_duelo}")
        numero_duelo += 1

    vencedor_final = jogador_1 if jogador_1.tem_cartas_no_campo() else jogador_2
    historico.push(f"Fim do combate: vitória de {vencedor_final.nome}.")
    return vencedor_final, relatorio
