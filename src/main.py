"""
Interface simples de terminal (CLI) para demonstração do Jogo de Cartas.

Responsável técnico: Bruno
Menu simplificado focado no fluxo principal da partida (`modo_partida_interativa`):
1. Jogar PVP (preparo, ordenação com Insertion Sort, turnos na CircularQueue,
   campo na PriorityQueue, combate recursivo e resumo com Merge Sort).
0. Sair.
"""

import os
import sys

# Garante importação correta executando tanto via `python -m src.main`
# quanto via `python src/main.py` na raiz do repositório.
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from src.core.combat import executar_combate_campos
from src.core.game import JogoCartas
from src.models.exceptions import CampoCheioError
from src.models.player import Carta, Jogador


def exibir_cartas(titulo: str, cartas: list[Carta]) -> None:
    print(f"\n--- {titulo} ({len(cartas)} carta(s)) ---")
    if not cartas:
        print("  (vazio)")
        return
    for idx, carta in enumerate(cartas):
        print(f"  [{idx}] {carta.resumo()}")


def exibir_resumo_final(jogo: JogoCartas, vencedor: Jogador) -> None:
    print("\n" + "=" * 65)
    print(f"VENCEDOR DA PARTIDA: {vencedor.nome}")
    print("=" * 65)

    for jog in (jogo.jogador_1, jogo.jogador_2):
        topo = jog.consultar_topo_descarte()
        topo_texto = topo.nome if topo else "nenhuma"
        print(
            f"  {jog.nome:10s} | Campo restante: {len(jog.campo)} | "
            f"Descarte (Stack): {len(jog.descarte)} (topo: {topo_texto})"
        )

    print(f"\nÚltimo evento no Histórico (Stack.peek O(1)): {jogo.historico.peek()}")

    descarte_ord = jogo.obter_descarte_ordenado(
        jogo.jogador_2 if vencedor is jogo.jogador_1 else jogo.jogador_1,
        criterio="ataque",
    )
    exibir_cartas("Descarte do perdedor ordenado por ATAQUE (Merge Sort)", descarte_ord)


def modo_partida_interativa() -> JogoCartas:
    jogo = JogoCartas("Jessie Pinkman", "Walter White")
    jogo.preparar_partida(cartas_no_baralho=15, cartas_mao_inicial=8)

    print("\n=== PARTIDA INTERATIVA (2 JOGADORES) ===")
    for jog in (jogo.jogador_1, jogo.jogador_2):
        exibir_cartas(f"Mão inicial de {jog.nome}", jog.mao)
        criterio = input(
            f"{jog.nome}, ordenar mão por [velocidade/ataque/defesa] (Enter = velocidade): "
        ).strip().lower() or "velocidade"
        if criterio not in ("velocidade", "ataque", "defesa"):
            criterio = "velocidade"
        jogo.ordenar_mao(jog, criterio=criterio, decrescente=True)
        exibir_cartas(f"Mão de {jog.nome} ordenada por {criterio} (Insertion Sort)", jog.mao)

    print("\n=== POSICIONAMENTO DE 5 CARTAS NO CAMPO (TURNOS NA CIRCULAR QUEUE) ===")
    while not (jogo.jogador_1.campo.is_full() and jogo.jogador_2.campo.is_full()):
        jog = jogo.proximo_turno()
        if jog.campo.is_full():
            continue
        exibir_cartas(f"Vez de {jog.nome} — escolha 1 carta da mão", jog.mao)
        try:
            entrada = input("Índice da carta (Enter = 0): ").strip()
            indice = int(entrada) if entrada else 0
            carta = jog.jogar_carta_no_campo(indice)
            msg = f"{jog.nome} baixou {carta.nome} (VEL {carta.speed}) no campo."
            jogo.historico.push(msg)
            print(f"  -> {msg}")
        except (ValueError, IndexError, CampoCheioError) as erro:
            print(f"  Aviso: {erro}. Tentando novamente com índice 0.")
            carta = jog.jogar_carta_no_campo(0)
            jogo.historico.push(f"{jog.nome} baixou {carta.nome} no campo.")

    vencedor, log_combate = executar_combate_campos(
        jogo.jogador_1, jogo.jogador_2, jogo.historico
    )
    for linha in log_combate:
        print(linha)

    exibir_resumo_final(jogo, vencedor)
    return jogo


def main() -> None:
    while True:
        print("\n" + "=" * 55)
        print("  ZING CARD LANCHES — JOGO DE CARTAS (ESTRUTURA DE DADOS)")
        print("=" * 55)
        print("1 - Jogar PVP")
        print("0 - Sair")

        opcao = input("\nEscolha uma opção: ").strip()

        if opcao == "1":
            modo_partida_interativa()
        elif opcao == "0":
            print("Encerrando o jogo.")
            break
        else:
            print("Opção inválida.")


if __name__ == "__main__":
    main()
