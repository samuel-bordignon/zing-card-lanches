# Zing Card Lanches — Jogo de Cartas (Estrutura de Dados)

Projeto prático da disciplina **Estrutura de Dados (UniSENAI / CDIA)** — Apresentação de **01/12**.

## Como executar

Na raiz do repositório (`zing-card-lanches`):

```bash
# Rodar o jogo / menu de demonstração no terminal
python -m src.main

# Rodar a suíte de testes unitários
python -m unittest discover -s tests -v
```

## Estrutura do Projeto e Divisão da Equipe

```text
zing-card-lanches/
├── src/
│   ├── utils/
│   │   ├── balanceamento_cartas.py  # Gerador oficial de 15 pontos e ataque 2d4
│   │   └── data_structures.py       # [Samuel] Estruturas base refinadas + correções de bugs
│   ├── models/
│   │   ├── exceptions.py            # [Bruno] Exceções próprias de regra de negócio
│   │   └── player.py                # [Bruno] Entidades Carta e Jogador (baralho, mão, campo, descarte)
│   ├── core/
│   │   ├── combat.py                # [Samuel] Iniciativa + combate recursivo + compra recursiva
│   │   ├── sorting.py               # [Pedro] Insertion Sort e Merge Sort estáveis (Aula 12)
│   │   └── game.py                  # [Pedro] Orquestrador com CircularQueue, Stack (log) e dict (catálogo)
│   └── main.py                      # [Bruno] Interface de terminal para demonstração
├── tests/
│   └── test_game.py                 # Testes automatizados de estruturas, regras, recursão e estabilidade
└── docs/
    └── ANALISE_APRESENTACAO_01_12.md # Guia completo de complexidade, recursividade, ordenação e roteiro
```

## Integrantes


- **Bruno:** Modelagem de domínio (`Carta`, `Jogador`, exceções), interface de terminal (`main.py`), retomada das estruturas do semestre e fechamento técnico.
- **Samuel:** Refinamento e correção de bugs em `data_structures.py`, motor de combate, critério de iniciativa e implementações recursivas (`combat.py`).
- **Pedro:** Implementação manual de `Insertion Sort` e `Merge Sort` estáveis (`sorting.py`), análise de estabilidade e integração da partida com `CircularQueue`, `Stack` e `dict` (`game.py`). 
