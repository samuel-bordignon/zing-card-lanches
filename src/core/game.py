"""
Orquestrador da partida, alternância de turnos e catálogo de cartas.

Responsável técnico: Pedro
Estruturas integradas:
- CircularQueue(2): alterna turnos entre Jogador 1 e Jogador 2 sem deslocar memória.
- Stack (historico): registra ações em O(1) para auditoria do evento mais recente.
- dict (catalogo): Tabela Hash mapeando nome -> Carta para consulta direta em O(1).
"""

from typing import Dict, List, Optional, Tuple

from src.core.combat import comprar_cartas_recursivo, executar_combate_campos
from src.core.sorting import insertion_sort_cartas, merge_sort_cartas
from src.models.player import Carta, Jogador, criar_carta_nomeada
from src.utils.balanceamento_cartas import generate_cards
from src.utils.data_structures import CircularQueue, Stack


NOMES_BASE = [
    "Dragão", "Cavaleiro", "Ninja", "Mago", "Orc",
    "Elfo", "Golem", "Lobo", "Vampiro", "Guerreiro",
    "Arqueiro", "Gigante", "Assassino", "Paladino", "Fênix",
    "Troll", "Feiticeira", "Pantera", "Samurai", "Grifo",
]


class JogoCartas:
    """Controla o ciclo de vida completo de uma partida entre 2 jogadores."""

    def __init__(self, nome_j1: str = "Jogador 1", nome_j2: str = "Jogador 2"):
        self.jogador_1: Jogador = Jogador(nome_j1)
        self.jogador_2: Jogador = Jogador(nome_j2)
        self.turnos: CircularQueue = CircularQueue(capacity=2)
        self.historico: Stack = Stack()
        self.catalogo: Dict[str, Carta] = {}

        # Inicializa a Fila Circular com os dois jogadores
        self.turnos.enqueue(self.jogador_1)
        self.turnos.enqueue(self.jogador_2)

    def proximo_turno(self) -> Jogador:
        """
        Avança o turno usando a CircularQueue(2):
        retira o jogador da frente (head) e o recoloca no fim (tail) via módulo % 2.
        """
        jogador_da_vez = self.turnos.dequeue()
        self.turnos.enqueue(jogador_da_vez)
        return jogador_da_vez

    def _criar_baralho_nomeado(self, quantidade: int, prefixo: str) -> List[Carta]:
        """Gera N cartas balanceadas (15 pontos), dá nomes únicos e registra no catálogo."""
        cartas_geradas = generate_cards(quantidade)
        baralho_nomeado: List[Carta] = []

        for indice, card in enumerate(cartas_geradas):
            nome_base = NOMES_BASE[indice % len(NOMES_BASE)]
            nome_unico = f"{nome_base}-{prefixo}{indice + 1}"
            carta = criar_carta_nomeada(card, nome_unico)
            self.catalogo[nome_unico] = carta
            baralho_nomeado.append(carta)

        return baralho_nomeado

    def preparar_partida(
        self,
        cartas_no_baralho: int = 15,
        cartas_mao_inicial: int = 8,
    ) -> None:
        """
        Prepara baralhos balanceados, empilha nos decks (Stack) e realiza a
        compra inicial da mão utilizando a função recursiva.
        """

        #cria as cartas do baralho inicial com base num número
        baralho_j1 = self._criar_baralho_nomeado(cartas_no_baralho, "J1-")
        baralho_j2 = self._criar_baralho_nomeado(cartas_no_baralho, "J2-")
        #empilha as cartas no baralho de saque
        self.jogador_1.carregar_baralho(baralho_j1)
        self.jogador_2.carregar_baralho(baralho_j2)

        comprar_cartas_recursivo(self.jogador_1, cartas_mao_inicial)
        comprar_cartas_recursivo(self.jogador_2, cartas_mao_inicial)

        self.historico.push(
            f"Partida preparada: {cartas_no_baralho} cartas/baralho, "
            f"{cartas_mao_inicial} cartas sacadas por jogador."
        )

    def ordenar_mao(
        self,
        jogador: Jogador,
        criterio: str = "velocidade",
        decrescente: bool = True,
    ) -> List[Carta]:
        """Ordena a mão do jogador com Insertion Sort estável."""
        jogador.mao = insertion_sort_cartas(
            jogador.mao, atributo=criterio, decrescente=decrescente
        )
        self.historico.push(
            f"{jogador.nome} ordenou a mão por {criterio} (Insertion Sort)."
        )
        return jogador.mao

    def preencher_campos_por_turnos_automatico(self) -> List[str]:
        """
        Alterna turnos com CircularQueue(2) até ambos os jogadores baixarem 5 cartas
        no campo de batalha (PriorityQueue). Em cada turno, o jogador escolhe a
        primeira carta da sua mão (já ordenada por Insertion Sort).
        """
        log_posicionamento: List[str] = []

        while not (self.jogador_1.campo.is_full() and self.jogador_2.campo.is_full()):
            jogador = self.proximo_turno()
            if not jogador.campo.is_full() and len(jogador.mao) > 0:
                carta = jogador.jogar_carta_no_campo(0)
                msg = (
                    f"[Turno - CircularQueue] {jogador.nome} baixou {carta.nome} "
                    f"(ATQ={carta.attack}, DEF={carta.defense}, VEL={carta.speed}) no campo."
                )
                self.historico.push(msg)
                log_posicionamento.append(msg)

        return log_posicionamento

    def buscar_carta_catalogo(self, nome: str) -> Optional[Carta]:
        """Consulta direta no catálogo via Tabela Hash (dict) em O(1)."""
        return self.catalogo.get(nome)

    def obter_catalogo_ordenado(
        self,
        criterio: str = "velocidade",
        decrescente: bool = True,
    ) -> List[Carta]:
        """Ordena todo o catálogo da partida usando Merge Sort estável O(n log n)."""
        todas = list(self.catalogo.values())
        return merge_sort_cartas(todas, atributo=criterio, decrescente=decrescente)

    def obter_descarte_ordenado(
        self,
        jogador: Jogador,
        criterio: str = "ataque",
        decrescente: bool = True,
    ) -> List[Carta]:
        """Retorna as cartas derrotadas do jogador ordenadas com Merge Sort estável."""
        return merge_sort_cartas(
            jogador.descarte.to_list(), atributo=criterio, decrescente=decrescente
        )

    def executar_partida_automatica(
        self,
        cartas_no_baralho: int = 15,
        cartas_mao_inicial: int = 8,
    ) -> Tuple[Jogador, List[str], List[str]]:
        """Executa uma demonstração completa da partida de ponta a ponta."""
        self.preparar_partida(cartas_no_baralho, cartas_mao_inicial)
        self.ordenar_mao(self.jogador_1, criterio="velocidade", decrescente=True)
        self.ordenar_mao(self.jogador_2, criterio="velocidade", decrescente=True)

        log_campo = self.preencher_campos_por_turnos_automatico()
        vencedor, log_combate = executar_combate_campos(
            self.jogador_1, self.jogador_2, self.historico
        )
        return vencedor, log_campo, log_combate
