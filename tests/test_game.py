"""
Testes automatizados para validação das estruturas, regras, recursividade e ordenação.
"""

import unittest

from src.core.combat import (
    comprar_cartas_recursivo,
    definir_iniciativa,
    resolver_duelo_recursivo,
)
from src.core.game import JogoCartas
from src.core.sorting import (
    insertion_sort_cartas,
    merge_sort_cartas,
    ordenar_multicriterio_estavel,
)
from src.models.exceptions import (
    BaralhoVazioError,
    CampoCheioError,
    CartaInvalidaError,
    MaoCheiaError,
)
from src.models.player import Carta, Jogador, criar_carta_validada
from src.utils.data_structures import CircularQueue, PriorityQueue, Queue, Stack


def _carta(nome: str, atq: int = 8, dfn: int = 11, vel: int = 5) -> Carta:
    return Carta(
        attack=atq,
        defense=dfn,
        speed=vel,
        attack_points=5,
        defense_points=5,
        speed_points=5,
        focus="teste",
        nome=nome,
    )


class TestEstruturasBase(unittest.TestCase):
    def test_queue_peek_retorna_primeiro_elemento_fifo(self):
        fila = Queue()
        fila.enqueue("A")
        fila.enqueue("B")
        fila.enqueue("C")
        self.assertEqual(fila.peek(), "A")
        self.assertEqual(fila.dequeue(), "A")
        self.assertEqual(fila.peek(), "B")

    def test_circular_queue_dequeue_vazia_nao_quebra(self):
        cq = CircularQueue(capacity=2)
        self.assertIsNone(cq.dequeue())
        cq.enqueue("J1")
        cq.enqueue("J2")
        self.assertTrue(cq.is_full())
        self.assertEqual(cq.dequeue(), "J1")
        cq.enqueue("J1")
        self.assertEqual(cq.dequeue(), "J2")
        self.assertEqual(cq.dequeue(), "J1")

    def test_priority_queue_limite_e_ordem_decrescente(self):
        pq = PriorityQueue(capacity=5)
        for i in range(5):
            pq.enqueue(f"C{i}", priority=(i + 1, 8, 10))
        self.assertTrue(pq.is_full())
        with self.assertRaises(OverflowError):
            pq.enqueue("Extra", priority=(10, 10, 10))
        self.assertEqual(pq.peek(), "C4")
        self.assertEqual(pq.dequeue(), "C4")


class TestModelosEExcecoes(unittest.TestCase):
    def test_limite_mao_10_e_baralho_vazio(self):
        jog = Jogador("Bruno")
        with self.assertRaises(BaralhoVazioError):
            jog.comprar_uma_carta()

        jog.carregar_baralho([_carta(f"C{i}") for i in range(12)])
        for _ in range(10):
            jog.comprar_uma_carta()
        with self.assertRaises(MaoCheiaError):
            jog.comprar_uma_carta()

    def test_limite_campo_5_e_descarte_stack(self):
        jog = Jogador("Bruno")
        jog.mao = [_carta(f"C{i}", vel=i + 1) for i in range(6)]
        for _ in range(5):
            jog.jogar_carta_no_campo(0)
        with self.assertRaises(CampoCheioError):
            jog.jogar_carta_no_campo(0)

        c1 = _carta("Primeira")
        c2 = _carta("Ultima")
        jog.enviar_para_descarte(c1)
        jog.enviar_para_descarte(c2)
        self.assertEqual(jog.consultar_topo_descarte().nome, "Ultima")

    def test_carta_invalida_dispara_excecao(self):
        with self.assertRaises(CartaInvalidaError):
            criar_carta_validada("Apelona", ataque=10, defesa=15, velocidade=10)


class TestRecursividadeECombate(unittest.TestCase):
    def test_compra_recursiva_respeita_limite_e_baralho(self):
        jog = Jogador("Samuel")
        jog.carregar_baralho([_carta(f"C{i}") for i in range(12)])
        compradas = comprar_cartas_recursivo(jog, 15)
        self.assertEqual(len(compradas), 10)
        self.assertEqual(len(jog.mao), 10)
        self.assertEqual(len(jog.baralho), 2)

    def test_iniciativa_cascata(self):
        j1, j2 = Jogador("J1"), Jogador("J2")
        _, _, _, _, motivo_vel = definir_iniciativa(
            j1, _carta("A", atq=6, dfn=10, vel=9), j2, _carta("B", atq=10, dfn=15, vel=5)
        )
        self.assertEqual(motivo_vel, "maior velocidade")

        vencedor, _, _, _, motivo_atq = definir_iniciativa(
            j1, _carta("A", atq=7, dfn=12, vel=6), j2, _carta("B", atq=9, dfn=10, vel=6)
        )
        self.assertEqual(vencedor, j2)
        self.assertEqual(motivo_atq, "desempate por ataque")

        vencedor_def, _, _, _, motivo_def = definir_iniciativa(
            j1, _carta("A", atq=8, dfn=13, vel=6), j2, _carta("B", atq=8, dfn=11, vel=6)
        )
        self.assertEqual(vencedor_def, j1)
        self.assertEqual(motivo_def, "desempate por defesa")

    def test_duelo_recursivo_termina_com_vencedor(self):
        j1, j2 = Jogador("J1"), Jogador("J2")
        c1 = _carta("Atacante", atq=10, dfn=11, vel=8)
        c2 = _carta("Defensor", atq=7, dfn=11, vel=5)
        vencedor, c_venc, perdedor, c_perd, eventos = resolver_duelo_recursivo(
            j1, c1, j2, c2
        )
        self.assertIn(vencedor, (j1, j2))
        self.assertNotEqual(vencedor, perdedor)
        self.assertNotEqual(c_venc, c_perd)
        self.assertGreaterEqual(len(eventos), 1)


class TestOrdenacaoEEstabilidade(unittest.TestCase):
    def test_estabilidade_insertion_e_merge_em_empates(self):
        cartas = [
            _carta("Primeiro-V6", atq=7, vel=6),
            _carta("Alto-V9", atq=6, vel=9),
            _carta("Segundo-V6", atq=9, vel=6),
            _carta("Terceiro-V6", atq=8, vel=6),
        ]

        ord_ins = insertion_sort_cartas(cartas, atributo="velocidade", decrescente=True)
        ord_mrg = merge_sort_cartas(cartas, atributo="velocidade", decrescente=True)

        esperado = ["Alto-V9", "Primeiro-V6", "Segundo-V6", "Terceiro-V6"]
        self.assertEqual([c.nome for c in ord_ins], esperado)
        self.assertEqual([c.nome for c in ord_mrg], esperado)

    def test_ordenacao_multicriterio_preserva_desempate_ataque(self):
        cartas = [
            _carta("Fraco-V6", atq=6, vel=6),
            _carta("Forte-V6", atq=10, vel=6),
            _carta("Medio-V6", atq=8, vel=6),
            _carta("Veloz-V9", atq=7, vel=9),
        ]
        _, final_ins = ordenar_multicriterio_estavel(cartas, usar_merge=False)
        _, final_mrg = ordenar_multicriterio_estavel(cartas, usar_merge=True)

        esperado = ["Veloz-V9", "Forte-V6", "Medio-V6", "Fraco-V6"]
        self.assertEqual([c.nome for c in final_ins], esperado)
        self.assertEqual([c.nome for c in final_mrg], esperado)


class TestPartidaCompleta(unittest.TestCase):
    def test_execucao_partida_automatica_completa(self):
        jogo = JogoCartas("Jogador 1", "Jogador 2")
        vencedor, log_campo, log_combate = jogo.executar_partida_automatica()

        self.assertIn(vencedor, (jogo.jogador_1, jogo.jogador_2))
        self.assertEqual(len(log_campo), 10)  # 5 cartas por jogador alternadas na CircularQueue
        self.assertGreaterEqual(len(log_combate), 5)
        self.assertEqual(len(jogo.catalogo), 30)
        self.assertFalse(jogo.historico.is_empty())

        perdedor = jogo.jogador_2 if vencedor is jogo.jogador_1 else jogo.jogador_1
        self.assertFalse(perdedor.tem_cartas_no_campo())
        self.assertEqual(len(perdedor.descarte), 5)


if __name__ == "__main__":
    unittest.main()
