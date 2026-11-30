"""
Algoritmos de ordenação de listas implementados manualmente (Aula 12).

Responsável técnico: Pedro
Métodos implementados:
- Insertion Sort (estável): ideal para a mão do jogador (lista pequena, até 10 cartas,
  frequentemente quase ordenada após novas compras). Melhor caso O(n), pior O(n^2),
  memória auxiliar O(1) para deslocamentos.
- Merge Sort (estável): ideal para listas maiores (baralho completo, catálogo ou
  relatório de descarte). Tempo O(n log n) em todos os casos, memória auxiliar O(n).
"""

from typing import List, Tuple

from src.models.player import Carta


ATRIBUTOS_VALIDOS = ("velocidade", "ataque", "defesa", "nome")


def _obter_chave(carta: Carta, atributo: str):
    """Extrai o valor do atributo escolhido para comparação em O(1)."""
    if atributo == "velocidade":
        return carta.speed
    if atributo == "ataque":
        return carta.attack
    if atributo == "defesa":
        return carta.defense
    if atributo == "nome":
        return carta.nome
    raise ValueError(
        f"Atributo de ordenação inválido: '{atributo}'. "
        f"Use um de: {', '.join(ATRIBUTOS_VALIDOS)}."
    )


def _deve_deslocar_insertion(valor_esquerda, valor_chave, decrescente: bool) -> bool:
    """
    Comparação estrita (< ou >) para garantir ESTABILIDADE no Insertion Sort:
    elementos com chave igual NÃO são deslocados, preservando sua ordem original.
    """
    if decrescente:
        return valor_esquerda < valor_chave
    return valor_esquerda > valor_chave


def insertion_sort_cartas(
    cartas: List[Carta],
    atributo: str = "velocidade",
    decrescente: bool = True,
) -> List[Carta]:
    """
    Ordena uma lista de cartas usando Insertion Sort estável.
    Retorna uma nova lista ordenada sem mutar a lista recebida.

    Aplicação principal no jogo: organizar a mão do jogador (até 10 cartas).
    """
    resultado = list(cartas)
    n = len(resultado)

    for i in range(1, n):
        chave = resultado[i]
        valor_chave = _obter_chave(chave, atributo)
        j = i - 1

        while j >= 0 and _deve_deslocar_insertion(
            _obter_chave(resultado[j], atributo),
            valor_chave,
            decrescente,
        ):
            resultado[j + 1] = resultado[j]
            j -= 1

        resultado[j + 1] = chave

    return resultado


def mesclar_cartas(
    esquerda: List[Carta],
    direita: List[Carta],
    atributo: str = "velocidade",
    decrescente: bool = True,
) -> List[Carta]:
    """
    Etapa de mesclagem do Merge Sort (Aula 12).

    Estabilidade: ao encontrar empate (==), escolhe sempre o elemento da lista
    'esquerda' primeiro (usando >= em decrescente e <= em crescente), preservando
    a ordem relativa original dos elementos empatados.
    """
    saida: List[Carta] = []
    i = 0
    j = 0
    tam_esq = len(esquerda)
    tam_dir = len(direita)

    while i < tam_esq and j < tam_dir:
        val_esq = _obter_chave(esquerda[i], atributo)
        val_dir = _obter_chave(direita[j], atributo)

        if decrescente:
            escolher_esquerda = val_esq >= val_dir
        else:
            escolher_esquerda = val_esq <= val_dir

        if escolher_esquerda:
            saida.append(esquerda[i])
            i += 1
        else:
            saida.append(direita[j])
            j += 1

    while i < tam_esq:
        saida.append(esquerda[i])
        i += 1

    while j < tam_dir:
        saida.append(direita[j])
        j += 1

    return saida


def merge_sort_cartas(
    cartas: List[Carta],
    atributo: str = "velocidade",
    decrescente: bool = True,
) -> List[Carta]:
    """
    Ordena uma lista de cartas usando Merge Sort estável (dividir para conquistar).

    Caso-base: len(cartas) <= 1.
    Aplicação principal no jogo: ordenar listas maiores (catálogo completo,
    baralho de N cartas ou relatório final de cartas derrotadas).
    """
    if len(cartas) <= 1:
        return list(cartas)

    meio = len(cartas) // 2
    esquerda = merge_sort_cartas(cartas[:meio], atributo, decrescente)
    direita = merge_sort_cartas(cartas[meio:], atributo, decrescente)
    return mesclar_cartas(esquerda, direita, atributo, decrescente)


def ordenar_multicriterio_estavel(
    cartas: List[Carta],
    usar_merge: bool = False,
) -> Tuple[List[Carta], List[Carta]]:
    """
    Demonstração prática da importância da estabilidade:
      Passo 1: ordena por ATAQUE (decrescente).
      Passo 2: ordena por VELOCIDADE (decrescente) usando algoritmo estável.

    Como o algoritmo é estável, cartas empatadas em VELOCIDADE mantêm
    automaticamente o maior ATAQUE na frente!
    """
    algoritmo = merge_sort_cartas if usar_merge else insertion_sort_cartas
    passo_1_ataque = algoritmo(cartas, atributo="ataque", decrescente=True)
    passo_2_velocidade = algoritmo(passo_1_ataque, atributo="velocidade", decrescente=True)
    return passo_1_ataque, passo_2_velocidade
