"""
GERADOR DE CARTAS BALANCEADAS — COBERTOR CURTO
==============================================

ATRIBUTOS
---------
Cada carta possui:
    ATAQUE
    DEFESA
    VELOCIDADE

O balanceamento usa 15 pontos internos:

    pontos_ataque + pontos_defesa + pontos_velocidade = 15

Cada atributo recebe no mínimo 1 e no máximo 10 pontos.
Portanto, aumentar muito um atributo obrigatoriamente reduz os outros.

Conversão dos pontos internos para os valores visíveis:

ATAQUE
    1-2  pontos -> 6
    3-4  pontos -> 7
    5-6  pontos -> 8
    7-8  pontos -> 9
    9-10 pontos -> 10

DEFESA
    1 ponto     -> 9
    2 pontos    -> 10
    3-4 pontos  -> 11
    5 pontos    -> 12
    6-7 pontos  -> 13
    8 pontos    -> 14
    9-10 pontos -> 15

VELOCIDADE
    valor visível = pontos internos
    faixa: 1 a 10


REGRAS DE COMBATE
-----------------
1. Cada jogador coloca 5 cartas no campo de batalha.

2. As cartas de cada jogador são ordenadas por VELOCIDADE,
   da maior para a menor. A carta mais rápida fica na frente.

3. As duas cartas que estão na frente se enfrentam.

4. A carta com maior VELOCIDADE começa atacando.
   Empates de velocidade ainda não estão definidos nesta versão
   das regras e devem receber uma regra específica posteriormente.

5. O ataque é calculado por:

       ataque_final = ATAQUE + d4 + d4

6. Resultado normal:

       ataque_final > DEFESA  -> ACERTO
       ataque_final <= DEFESA -> ERRO

7. Críticos:

       dados 1 + 1 -> ERRO CRÍTICO
       O ataque sempre erra.

       dados 4 + 4 -> ACERTO CRÍTICO
       O ataque sempre acerta.

   Cada um desses resultados possui probabilidade de:

       1 / 16 = 6,25%

8. Em caso de ACERTO:
       - a carta defensora é destruída;
       - a carta destruída vai para o descarte;
       - a próxima carta do jogador ocupa a frente;
       - o novo confronto volta a considerar a velocidade
         das duas cartas da frente.

9. Em caso de ERRO:
       - a carta defensora passa imediatamente a atacar;
       - atacante e defensor trocam de papel;
       - o confronto continua.

10. O combate termina quando um dos jogadores não possui
    mais cartas no campo de batalha.


MODOS DO GERADOR
----------------
1. Validar carta criada pelo usuário
   O usuário informa ATAQUE, DEFESA e VELOCIDADE.

   Se a combinação puder ser produzida por uma distribuição
   válida de 15 pontos, a carta é considerada balanceada.

   Caso contrário, são apresentadas 3 alternativas balanceadas
   próximas da carta enviada.

2. Gerar carta por tipo
   Tipos disponíveis:
       ataque
       defesa
       veloz

   O atributo principal deve:
       - possuir pelo menos 7 pontos internos;
       - possuir mais pontos que cada um dos outros atributos.

   Os demais valores são escolhidos aleatoriamente, mantendo
   a soma total em 15 pontos.

3. Gerar N cartas
   As cartas são divididas o mais igualmente possível entre:
       ataque
       defesa
       veloz

   Se N não for divisível por 3, as cartas restantes são
   distribuídas aleatoriamente entre os três tipos.
"""

from dataclasses import dataclass
from random import choice, randint, sample, shuffle
from typing import Optional


TOTAL_POINTS = 15
MIN_POINTS = 1
MAX_POINTS = 10
MIN_FOCUS_POINTS = 7

ATTACK_MIN, ATTACK_MAX = 6, 10
DEFENSE_MIN, DEFENSE_MAX = 9, 15
SPEED_MIN, SPEED_MAX = 1, 10


ATTACK_BY_POINTS = {
    1: 6, 2: 6,
    3: 7, 4: 7,
    5: 8, 6: 8,
    7: 9, 8: 9,
    9: 10, 10: 10,
}

DEFENSE_BY_POINTS = {
    1: 9,
    2: 10,
    3: 11, 4: 11,
    5: 12,
    6: 13, 7: 13,
    8: 14,
    9: 15, 10: 15,
}


@dataclass(frozen=True)
class Card:
    attack: int
    defense: int
    speed: int
    attack_points: int
    defense_points: int
    speed_points: int
    focus: str = "balanceada"

    @property
    def total_points(self) -> int:
        return self.attack_points + self.defense_points + self.speed_points

    @property
    def stats_key(self) -> tuple[int, int, int]:
        return self.attack, self.defense, self.speed

    def __str__(self) -> str:
        return (
            f"ATQ={self.attack:2d} | DEF={self.defense:2d} | "
            f"VEL={self.speed:2d} | "
            f"pontos=({self.attack_points}, "
            f"{self.defense_points}, {self.speed_points}) | "
            f"total={self.total_points} | foco={self.focus}"
        )


@dataclass(frozen=True)
class AttackResult:
    die_1: int
    die_2: int
    attack_total: int
    hit: bool
    critical: Optional[str] = None

    def __str__(self) -> str:
        if self.critical == "critical_miss":
            result = "ERRO CRÍTICO"
        elif self.critical == "critical_hit":
            result = "ACERTO CRÍTICO"
        elif self.hit:
            result = "ACERTO"
        else:
            result = "ERRO"

        return (
            f"dados={self.die_1}+{self.die_2} | "
            f"ataque final={self.attack_total} | {result}"
        )


def build_all_allocations() -> list[tuple[int, int, int]]:
    """Gera as 73 distribuições válidas de 15 pontos."""
    allocations = []

    for pa in range(MIN_POINTS, MAX_POINTS + 1):
        for pd in range(MIN_POINTS, MAX_POINTS + 1):
            pv = TOTAL_POINTS - pa - pd

            if MIN_POINTS <= pv <= MAX_POINTS:
                allocations.append((pa, pd, pv))

    return allocations


ALL_ALLOCATIONS = build_all_allocations()


def card_from_allocation(
    attack_points: int,
    defense_points: int,
    speed_points: int,
    focus: str = "balanceada",
) -> Card:
    """Converte pontos internos em atributos visíveis."""

    points = (attack_points, defense_points, speed_points)

    if any(p < MIN_POINTS or p > MAX_POINTS for p in points):
        raise ValueError("Cada atributo deve receber entre 1 e 10 pontos.")

    if sum(points) != TOTAL_POINTS:
        raise ValueError(f"A distribuição precisa somar {TOTAL_POINTS} pontos.")

    return Card(
        attack=ATTACK_BY_POINTS[attack_points],
        defense=DEFENSE_BY_POINTS[defense_points],
        speed=speed_points,
        attack_points=attack_points,
        defense_points=defense_points,
        speed_points=speed_points,
        focus=focus,
    )


def build_visible_balanced_cards() -> list[Card]:
    """
    Constrói todas as combinações visíveis balanceadas.

    Como ATQ e DEF comprimem 10 níveis internos em menos valores
    visíveis, distribuições internas diferentes podem gerar a
    mesma combinação ATQ/DEF/VEL.
    """
    unique: dict[tuple[int, int, int], Card] = {}

    def centrality(card: Card) -> int:
        return (
            (card.attack_points - 5) ** 2
            + (card.defense_points - 5) ** 2
            + (card.speed_points - 5) ** 2
        )

    for allocation in ALL_ALLOCATIONS:
        card = card_from_allocation(*allocation)
        current = unique.get(card.stats_key)

        if current is None or centrality(card) < centrality(current):
            unique[card.stats_key] = card

    return list(unique.values())


ALL_BALANCED_CARDS = build_visible_balanced_cards()


def compatible_allocations(
    attack: int,
    defense: int,
    speed: int,
) -> list[tuple[int, int, int]]:
    """Encontra distribuições válidas que produzem a carta informada."""

    matches = []

    for allocation in ALL_ALLOCATIONS:
        card = card_from_allocation(*allocation)

        if card.stats_key == (attack, defense, speed):
            matches.append(allocation)

    return matches


def normalized_distance(
    card: Card,
    attack: int,
    defense: int,
    speed: int,
) -> float:
    """
    Distância normalizada entre a carta enviada e uma carta válida.

    A normalização impede que DEF ou VEL tenham peso artificialmente
    maior apenas por possuírem faixas numéricas diferentes.
    """

    da = (card.attack - attack) / (ATTACK_MAX - ATTACK_MIN)
    dd = (card.defense - defense) / (DEFENSE_MAX - DEFENSE_MIN)
    dv = (card.speed - speed) / (SPEED_MAX - SPEED_MIN)

    return da**2 + dd**2 + dv**2


def suggest_balanced_cards(
    attack: int,
    defense: int,
    speed: int,
    amount: int = 3,
) -> list[Card]:
    """Sugere as cartas balanceadas mais próximas da carta enviada."""

    ordered = sorted(
        ALL_BALANCED_CARDS,
        key=lambda card: (
            normalized_distance(card, attack, defense, speed),
            abs(card.attack - attack)
            + abs(card.defense - defense)
            + abs(card.speed - speed),
        ),
    )

    return ordered[:amount]


def validate_card(
    attack: int,
    defense: int,
    speed: int,
) -> tuple[bool, list[tuple[int, int, int]], list[Card]]:
    """
    Valida uma carta.

    Retorna:
        balanceada?
        distribuições internas compatíveis
        três sugestões, caso não esteja balanceada
    """

    allocations = compatible_allocations(attack, defense, speed)

    if allocations:
        return True, allocations, []

    return False, [], suggest_balanced_cards(attack, defense, speed, 3)


FOCUS_INDEX = {
    "ataque": 0,
    "defesa": 1,
    "veloz": 2,
}


def normalize_focus(focus: str) -> str:
    aliases = {
        "ataque": "ataque",
        "atq": "ataque",
        "defesa": "defesa",
        "def": "defesa",
        "veloz": "veloz",
        "velocidade": "veloz",
        "vel": "veloz",
    }

    key = focus.strip().lower()

    if key not in aliases:
        raise ValueError("Tipo inválido. Use ataque, defesa ou veloz.")

    return aliases[key]


def build_focus_pool(focus: str) -> list[Card]:
    """
    Cria o pool de um tipo.

    O atributo principal:
        >= 7 pontos
        > cada um dos demais atributos
    """

    focus = normalize_focus(focus)
    index = FOCUS_INDEX[focus]
    unique: dict[tuple[int, int, int], Card] = {}

    for allocation in ALL_ALLOCATIONS:
        main = allocation[index]

        if main < MIN_FOCUS_POINTS:
            continue

        if any(main <= allocation[i] for i in range(3) if i != index):
            continue

        card = card_from_allocation(*allocation, focus=focus)
        unique.setdefault(card.stats_key, card)

    return list(unique.values())


FOCUS_POOLS = {
    focus: build_focus_pool(focus)
    for focus in FOCUS_INDEX
}


def generate_card(focus: str) -> Card:
    """Gera uma carta aleatória do tipo solicitado."""

    focus = normalize_focus(focus)
    return choice(FOCUS_POOLS[focus])


def take_random_cards(cards: list[Card], amount: int) -> list[Card]:
    """
    Evita repetição até esgotar o pool.
    Se a quantidade pedida for maior, inicia um novo ciclo.
    """

    result = []

    while amount > 0:
        cycle_size = min(amount, len(cards))
        result.extend(sample(cards, cycle_size))
        amount -= cycle_size

    return result


def generate_cards(amount: int) -> list[Card]:
    """
    Gera N cartas divididas de forma uniforme entre
    ataque, defesa e veloz.
    """

    if amount <= 0:
        raise ValueError("A quantidade deve ser maior que zero.")

    focuses = ["ataque", "defesa", "veloz"]
    base, remainder = divmod(amount, 3)

    counts = {focus: base for focus in focuses}

    extra_focuses = focuses.copy()
    shuffle(extra_focuses)

    for focus in extra_focuses[:remainder]:
        counts[focus] += 1

    result = []

    for focus in focuses:
        result.extend(
            take_random_cards(
                FOCUS_POOLS[focus],
                counts[focus],
            )
        )

    shuffle(result)
    return result


def attack_test(attacker: Card, defender: Card) -> AttackResult:
    """
    Executa um ataque usando exatamente a regra de 2d4.
    """

    d1 = randint(1, 4)
    d2 = randint(1, 4)
    attack_total = attacker.attack + d1 + d2

    if d1 == 1 and d2 == 1:
        return AttackResult(
            d1, d2, attack_total,
            hit=False,
            critical="critical_miss",
        )

    if d1 == 4 and d2 == 4:
        return AttackResult(
            d1, d2, attack_total,
            hit=True,
            critical="critical_hit",
        )

    return AttackResult(
        d1,
        d2,
        attack_total,
        hit=attack_total > defender.defense,
    )


def print_cards(cards: list[Card]) -> None:
    for i, card in enumerate(cards, start=1):
        print(f"{i:3d}. {card}")


def menu_validate() -> None:
    attack = int(input("Ataque: "))
    defense = int(input("Defesa: "))
    speed = int(input("Velocidade: "))

    balanced, allocations, suggestions = validate_card(
        attack,
        defense,
        speed,
    )

    if balanced:
        print("\nCarta BALANCEADA.")
        print("Distribuições internas compatíveis:")

        for pa, pd, pv in allocations:
            print(f"  ({pa}, {pd}, {pv}) -> total={pa + pd + pv}")

        return

    print("\nCarta NÃO BALANCEADA.")
    print("Três alternativas próximas:")
    print_cards(suggestions)


def menu_generate_one() -> None:
    focus = input("Tipo [ataque / defesa / veloz]: ")
    print("\nCarta gerada:")
    print(generate_card(focus))


def menu_generate_many() -> None:
    amount = int(input("Quantidade de cartas: "))
    cards = generate_cards(amount)

    print(f"\n{len(cards)} cartas geradas:")
    print_cards(cards)

    counts = {"ataque": 0, "defesa": 0, "veloz": 0}

    for card in cards:
        counts[card.focus] += 1

    print("\nDistribuição:")
    for focus, count in counts.items():
        print(f"  {focus:7s}: {count}")


def main() -> None:
    print(f"{len(ALL_ALLOCATIONS)} distribuições internas válidas.")
    print(f"{len(ALL_BALANCED_CARDS)} cartas visíveis distintas.")

    while True:
        print(
            "\n1 - Validar carta"
            "\n2 - Gerar carta por tipo"
            "\n3 - Gerar N cartas"
            "\n0 - Sair"
        )

        option = input("\nEscolha: ").strip()

        try:
            if option == "1":
                menu_validate()
            elif option == "2":
                menu_generate_one()
            elif option == "3":
                menu_generate_many()
            elif option == "0":
                break
            else:
                print("Opção inválida.")

        except ValueError as error:
            print(f"Erro: {error}")


if __name__ == "__main__":
    main()