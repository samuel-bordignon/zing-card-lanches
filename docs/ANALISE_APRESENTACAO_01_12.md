# Guia Técnico da Apresentação — Jogo de Cartas (01/12)

**Disciplina:** Estrutura de Dados — UniSENAI / FIESC  
**Grupo:** Bruno, Samuel e Pedro  
**Duração planejada:** ~17 minutos (dentro da faixa obrigatória de 15 a 20 minutos)

---

## 1. Retomada Obrigatória do Semestre (~3 min — Bruno)

### 1.1 Premissa e Fluxo do Jogo
Jogo de cartas para **2 jogadores** seguindo o fluxo:
`Baralho (saque) → Mão (até 10 cartas) → Campo de Batalha (5 cartas ordenadas por Velocidade) → Descarte (derrotadas)`.

- **Balanceamento (15 pontos internos):** $p_a + p_d + p_v = 15$ (cada atributo de 1 a 10), convertidos para os valores visíveis `ATQ (6..10)`, `DEF (9..15)` e `VEL (1..10)` via `balanceamento_cartas.py`.
- **Combate:** `ataque_final = ATQ + d4 + d4`; `> DEF` acerta (defensor vai ao descarte); `<= DEF` erra (defensor contra-ataca imediatamente); `1+1` erro crítico; `4+4` acerto crítico. Iniciativa: **maior Velocidade (`VEL`)**; em caso de empate, **sorteio (50/50)**.

### 1.2 Estruturas Empregadas no Projeto

| Elemento do Jogo | Estrutura | Operações Principais | Justificativa Conectada à Regra |
| :--- | :--- | :--- | :--- |
| **Baralho de Saque** | `Stack` (Pilha) | `push`, `pop`, `is_empty` | Compras ocorrem estritamente do topo (LIFO); o jogador não acessa o meio nem o fundo. |
| **Mão do Jogador** | `list` (limite 10) | `append`, `pop(i)`, indexação | Exige acesso aleatório para o jogador visualizar todas as cartas e escolher livremente qual baixar. |
| **Campo de Batalha** | `PriorityQueue` (limite 5) | `enqueue`, `dequeue`, `peek` | Mantém automaticamente a carta de maior prioridade `(VEL, ATQ, DEF)` na frente do combate. |
| **Pilha de Descarte** | `Stack` (Pilha) | `push`, `peek` | Acumula cartas derrotadas com a última eliminada visível no topo em $O(1)$. |
| **Alternância de Turnos** | `CircularQueue(2)` | `dequeue`, `enqueue` | Alterna J1 e J2 em ciclo infinito usando módulo `(pos + 1) % 2`, sem realocar nem deslocar elementos. |
| **Histórico (Log)** | `Stack` (Pilha) | `push`, `peek` | Registra cada evento e permite consultar a última ação em $O(1)$ (base para *undo*). |
| **Catálogo de Cartas** | `dict` (Tabela Hash) | `catalogo[nome]`, `.get(nome)` | Permite busca direta de qualquer carta pelo nome em $O(1)$ médio, sem percorrer listas. |

### 1.3 Evolução Incremental (Decisões Revisadas)
1. **Descarte migrado de `Queue` (Fila) para `Stack` (Pilha):** na primeira entrega o descarte havia sido anotado como Fila, mas no comportamento real de um jogo de cartas a última carta destruída fica no topo do cemitério (LIFO). A correção foi consolidada em `Jogador.descarte = Stack()`.
2. **Correção de 2 bugs no `data_structures.py` base:**
   - `Queue.peek()` retornava `self._data[-1]` (fim da fila) em vez de `self._data[0]` (frente da fila FIFO).
   - `CircularQueue.dequeue()` disparava `IndexError` quando vazia, mas o bloco `except` capturava `OverflowError`, deixando a exceção escapar sem tratamento.
3. **Evolução da `PriorityQueue`:** recebeu parâmetro opcional `capacity=5` (campo limitado) e suporte à tupla `(speed, attack, defense)` como prioridade para refletir os critérios de desempate da iniciativa.

---

## 2. Complexidade Assintótica dos Métodos e Funções (~5 min — Bruno, Samuel e Pedro)

> **Regra da avaliação rigorosamente seguida:** *na análise de cada função, desconsidera-se o custo das funções chamadas e das funções embutidas (built-ins). A justificativa baseia-se apenas nos laços, condicionais e operações locais.*  
> *(Quando relevante para a discussão técnica, registramos entre parênteses o custo acumulado real apenas como observação complementar.)*

### 2.1 Bloco do Bruno — `src/models/player.py` e `src/models/exceptions.py`

| Função / Método | Complexidade Local | Justificativa (laços, condicionais e operações locais) |
| :--- | :---: | :--- |
| `Carta.resumo` / `criar_carta_nomeada` | **$O(1)$** | Sem laços; apenas formatação de string / instanciação de registro. |
| `criar_carta_validada` | **$O(1)$** | Sem laços; apenas 1 condicional `if not balanceada` e atribuições locais. |
| `Jogador.carregar_baralho` | **$O(n)$** | 1 laço `for` percorrendo as $n$ cartas recebidas, executando 1 operação por iteração. |
| `Jogador.comprar_uma_carta` | **$O(1)$** | Sem laços; apenas 2 condicionais (`if` de mão cheia e baralho vazio) e atribuições. |
| `Jogador.jogar_carta_no_campo` | **$O(1)$** | Sem laços; 2 condicionais de validação e criação da tupla de prioridade *(desconsiderando `pop(i)` e `enqueue`)*. |
| `Jogador.enviar_para_descarte` / `consultar_topo_descarte` / `carta_da_frente` / `remover_carta_da_frente` / `tem_cartas_no_campo` | **$O(1)$** | Sem laços; no máximo 1 condicional `if` e retorno direto. |

### 2.2 Bloco do Samuel — `src/utils/data_structures.py` e `src/core/combat.py`

| Função / Método | Complexidade Local | Justificativa (laços, condicionais e operações locais) |
| :--- | :---: | :--- |
| `Stack.push` / `pop` / `peek` / `is_empty` | **$O(1)$** | Sem laços; condicionais simples e acesso direto ao fim da lista. |
| `Queue.enqueue` / `dequeue` / `peek` | **$O(1)$** local | Sem laços locais *(obs.: `pop(0)` é built-in, portanto desconsiderado na regra local; na prática deslocaria $n$ itens em $O(n)$)*. |
| `CircularQueue.enqueue` / `dequeue` / `peek` | **$O(1)$** | Sem laços; apenas condicionais, acesso por índice (`_head`/`_tail`) e módulo `%` (custo constante inclusive na prática). |
| `PriorityQueue._get_priority_index` | **$O(n)$** pior / **$O(1)$** melhor | 1 laço `for` sobre `self._data` com `if` interno. Para logo na 1ª iteração se a nova prioridade for maior que o topo ($O(1)$), ou percorre todos os $n$ elementos no pior caso ($O(n)$). |
| `PriorityQueue.enqueue` | **$O(1)$** local | Sem laços locais; 1 `if` e atribuições *(obs.: considerando `_get_priority_index` e fatiamento, o custo total seria $O(n)$)*. |
| `PriorityQueue.to_list` | **$O(n)$** | 1 laço `for` percorrendo todos os $n$ itens internos de `self._data`. |
| `definir_iniciativa` | **$O(1)$** | Sem laços; sequência fixa de no máximo 3 comparações `if` (maior velocidade ou sorteio em caso de empate). |
| `comprar_cartas_recursivo` | **$O(1)$** por chamada / **$O(k)$** chamadas | Sem laços dentro da função; a recursão executa $k$ passos onde $k = \min(\text{qtd}, 10 - |\text{mão}|, |\text{baralho}|)$. Como a mão tem teto fixo 10, $k \le 10$. |
| `resolver_duelo_recursivo` | **$O(1)$** por chamada / **$O(t)$** chamadas | Sem laços; apenas condicionais de acerto e trava de profundidade. Executa $t$ trocas de golpe até o acerto (limitado por `limite_profundidade=50`). |
| `executar_combate_campos` | **$O(m)$** | 1 laço `while` que elimina 1 carta por iteração; com $m = m_1 + m_2$ cartas nos dois campos, executa no máximo $m - 1$ iterações (para 5+5 cartas, no máximo 9 duelos). |

### 2.3 Bloco do Pedro — `src/core/sorting.py` e `src/core/game.py`

| Função / Método | Complexidade Local | Justificativa (laços, condicionais e operações locais) |
| :--- | :---: | :--- |
| `_obter_chave` / `_deve_deslocar_insertion` | **$O(1)$** | Sem laços; apenas condicionais `if` diretos. |
| `insertion_sort_cartas` | **$O(n)$** melhor / **$O(n^2)$** médio e pior | Laço externo `for` executa $n - 1$ vezes. Laço interno `while` executa $0$ vezes se já ordenado ($O(n)$) e até $i$ deslocamentos se invertido: $\sum_{i=1}^{n-1} i = \frac{n(n-1)}{2} \Rightarrow O(n^2)$. |
| `mesclar_cartas` | **$O(n)$** | Três laços `while` sequenciais (não aninhados). Os índices `i` e `j` só avançam e percorrem cada elemento de `esquerda` ($n_1$) e `direita` ($n_2$) exatamente uma vez: $O(n_1 + n_2) = O(n)$. |
| `merge_sort_cartas` | **$O(1)$** local / **$O(n \log n)$** total | Localmente tem apenas 1 `if` (caso-base) e cálculo de `meio`. Pela recorrência $T(n) = 2T(n/2) + O(n)$ (divisão em $\log_2 n$ níveis × mesclagem linear), resulta em $O(n \log n)$ em **todos os casos**. |
| `JogoCartas.proximo_turno` / `buscar_carta_catalogo` | **$O(1)$** | Sem laços; operações pontuais em `CircularQueue` e `dict`. |
| `JogoCartas._criar_baralho_nomeado` | **$O(n)$** | 1 laço `for` sobre as $n$ cartas geradas. |
| `JogoCartas.preencher_campos_por_turnos_automatico` | **$O(c)$** | 1 laço `while` que posiciona 1 carta por iteração até preencher a capacidade total $c$ dos dois campos (10 iterações no jogo padrão). |

---

## 3. Recursividade no Jogo (~4 min — Samuel)

Implementamos **dois pontos naturais e funcionais de recursividade** em `src/core/combat.py`:

### 3.1 Ponto Principal: Resolução de Duelo (`resolver_duelo_recursivo`)
- **Como funciona:** cada chamada representa **um ataque** (`ataque_final = ATQ + d4 + d4`). Se errar, a regra do jogo diz que *"o defensor passa imediatamente a atacar"*. A função simplesmente chama a si mesma invertendo `(atacante, defensor) -> (defensor, atacante)`.
- **Caso-base:**
  1. `resultado.hit == True` (acerto normal ou acerto crítico `4+4`): o defensor é destruído e a recursão retorna vencedor, perdedor e lista de eventos.
  2. Trava de segurança `limite_profundidade <= 1` (padrão 50): evita `RecursionError` em cenários estatisticamente extremos de dezenas de erros seguidos.
- **Por que faz sentido:** o duelo tem natureza **autossimilar** — um contra-ataque é exatamente o mesmo problema de ataque com os papéis invertidos. Como o acerto crítico `4+4` tem probabilidade de $1/16$ (6,25%) somado aos acertos normais, a pilha de recursão quase sempre encerra em 1 a 4 chamadas (muito abaixo do limite de 1000 do Python).

### 3.2 Ponto Complementar: Compra em Lote (`comprar_cartas_recursivo`)
- **Como funciona:** para comprar $N$ cartas iniciais, compra 1 carta do topo da `Stack` e delega a compra das $N - 1$ restantes para a próxima chamada recursiva.
- **Caso-base:** `quantidade <= 0`, ou `len(jogador.mao) >= 10` (mão cheia), ou `baralho.is_empty()`.
- **Por que faz sentido:** reduz o problema em exatamente 1 unidade por passo com profundidade máxima garantida de 10 chamadas (limite físico da mão), integrando diretamente as exceções e regras de limite do jogo.

*(Bônus de conexão com o Pedro: o `merge_sort_cartas` também usa recursão por divisão e conquista, com caso-base `len(cartas) <= 1`!)*

---

## 4. Ordenação de Listas e Estabilidade (~3–4 min — Pedro)

Em `src/core/sorting.py`, implementamos dois métodos da **Aula 12** manualmente (sem `sorted()`):

### 4.1 Onde ordenar, com qual critério e qual algoritmo?

1. **Mão do Jogador (até 10 cartas) → `Insertion Sort`**
   - **Critério:** escolhido pelo jogador (`velocidade`, `ataque` ou `defesa`, decrescente) para facilitar a decisão tática de qual carta baixar no campo.
   - **Por que `Insertion Sort`?**
     - A mão é uma **lista pequena** ($n \le 10$), cenário em que algoritmos simples superam o overhead recursivo do Merge Sort.
     - Quando o jogador compra 1 carta nova e reordena a mão, a lista já está **quase ordenada**, aproveitando o **melhor caso $O(n)$** do Insertion Sort.
     - Usa **memória auxiliar $O(1)$** nos deslocamentos (in-place sobre a cópia) e é **estável**.

2. **Catálogo Completo / Baralho de $N$ Cartas / Relatório de Descarte → `Merge Sort`**
   - **Critério:** `velocidade`, `ataque`, `defesa` ou `nome` para relatórios e ordenação de conjuntos maiores.
   - **Por que `Merge Sort`?**
     - Garante **$O(n \log n)$ mesmo no pior caso** (evitando degradação quadrática $O(n^2)$ se o baralho crescer para dezenas ou centenas de cartas).
     - Também é **estável** (na função `mesclar_cartas`, empates favorecem o elemento da sublista `esquerda` via `>=` / `<=`).

### 4.2 Faz diferença usar ordenação estável ou instável?
**Sim, faz diferença direta no jogo por dois motivos concretos:**
1. **Ordenação multicritério limpa (refletindo a estratégia de ataque e velocidade):** se o jogador ordenar a mão primeiro por **Ataque** e depois por **Velocidade**, um algoritmo **estável** preserva o maior Ataque na frente sempre que duas cartas empatarem em Velocidade. Um algoritmo instável embaralharia os empates e destruiria o critério anterior! *(Implementado em `ordenar_multicriterio_estavel()` em `src/core/sorting.py`.)*
2. **Previsibilidade visual na mão do jogador:** cartas com mesma Velocidade mantêm a ordem original em que o jogador comprou/estava acostumado a vê-las na tela, evitando que cartas "pulem" de posição sem motivo a cada reordenação.

---

## 5. Tabela de Responsabilidades e Roteiro — Fluxo Simplificado do `main()` (15–20 min)

O fluxo principal foi simplificado em `src/main.py` (`1 - Jogar PVP` / `0 - Sair`) para que a apresentação siga diretamente as **5 fases de `modo_partida_interativa()`** (diagrama em `docs/Fluxo_Main_Revisao_Apresentacao.excalidraw.md`):

| Integrante | Fases no Fluxo (`main()`) | Responsabilidade técnica | Parte a apresentar (01/12) | Tempo |
| :--- | :--- | :--- | :--- | :---: |
| **Bruno** | Entrada `main()` + **Fase 1** (baralho/catálogo) + abertura da **Fase 5** | Exceções (`exceptions.py`), entidades `Carta`/`Jogador` (`player.py`), interface CLI (`main.py`), consolidação conceitual do semestre. | Retomada do semestre (regras, estruturas, evolução `Fila -> Stack` no descarte e correção dos 2 bugs) + fluxo inicial (`_criar_baralho_nomeado` $O(n)$, `catalogo` Hash $O(1)$, `carregar_baralho` $O(n)$ na `Stack`) + complexidade $O(1)$ de `player.py` e `Stack.peek()` no resumo final. | **5 min** |
| **Pedro** | **Fase 2** (ordenar mão) + **Fase 3** (turnos/campo) + fechamento da **Fase 5** | Algoritmos `Insertion Sort` e `Merge Sort` (`sorting.py`), estabilidade e orquestrador de turnos/catálogo (`game.py`). | **Ordenação de listas + Estabilidade**: `Insertion Sort` na mão ($O(n)$ melhor / $O(n^2)$ pior) vs `Merge Sort` no descarte/catálogo ($O(n \log n)$ sempre, `mesclar_cartas` $O(n)$), justificativa prática de estabilidade + `CircularQueue(2)` ($O(1)$) e `PriorityQueue(5)` no posicionamento. | **6 min** |
| **Samuel** | **Fase 1** (compra recursiva) + **Fase 4** (combate dos campos) | Refinamento de `data_structures.py`, critério de iniciativa e motor de combate recursivo (`combat.py`). | **Recursividade no jogo** (`comprar_cartas_recursivo` e `resolver_duelo_recursivo` com casos-base e passo recursivo) + complexidade local de `executar_combate_campos` ($O(m)$), `definir_iniciativa` ($O(1)$) e estruturas em `data_structures.py`. | **6 min** |

**Total estimado:** **17 minutos** (sobrando 3 minutos de margem para perguntas do professor dentro do limite de 20 min).

---

## 6. Checklist Final Antes da Apresentação
- [x] Todos os 4 itens obrigatórios cobertos (Complexidade local sem built-ins, Recursividade com caso-base, Ordenação + Estabilidade, Justificativas técnicas)?
- [x] Retomada obrigatória do semestre incluída no início?
- [x] Cada integrante possui arquivos e fases claros no repositório e fala proporcional na apresentação?
- [x] Fluxo simplificado em `src/main.py` (`python -m src.main`, opção 1 — PVP) percorre todas as 5 fases do diagrama?
