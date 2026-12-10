
import networkx as nx
import matplotlib.pyplot as plt
from itertools import combinations
from time import perf_counter

# ============================================================
# 1. CONFIGURACAO DO MAPA
# ============================================================

G = nx.grid_2d_graph(10, 10)

for u, v in G.edges():
    G[u][v]["weight"] = 1.0

pos = {no: no for no in G.nodes()}

base = (0, 0)

# Tres cenarios de teste
cenarios = {
    "Pequeno": {
        1: (2, 0),
        2: (5, 1),
        3: (4, 3),
        4: (1, 2),
        5: (7, 4),
        6: (3, 8),
    },

    "Intermediario": {
        1: (2, 0),
        2: (5, 1),
        3: (4, 3),
        4: (1, 2),
        5: (0, 5),
        6: (3, 5),
        7: (8, 2),
        8: (6, 7),
        9: (2, 9),
    },

    "Grande": {
        1: (2, 0),
        2: (5, 1),
        3: (4, 3),
        4: (1, 2),
        5: (0, 5),
        6: (3, 5),
        7: (5, 5),
        8: (2, 4),
        9: (8, 2),
        10: (6, 7),
        11: (2, 9),
        12: (9, 6),
        13: (0, 9),
        14: (9, 0),
        15: (8, 4),
    }
}


# ============================================================
# 2. HEURISTICA E CALCULO DOS CAMINHOS
# ============================================================

def heuristica(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def calcular_distancias(ecopontos):

    pontos = [base] + list(ecopontos.values())

    distancias = {}

    for a, b in combinations(pontos, 2):

        caminho = nx.astar_path(
            G,
            a,
            b,
            heuristic=heuristica,
            weight="weight"
        )

        distancia = nx.path_weight(
            G,
            caminho,
            weight="weight"
        )

        distancias[(a, b)] = distancia
        distancias[(b, a)] = distancia

    for ponto in pontos:
        distancias[(ponto, ponto)] = 0

    return distancias


# ============================================================
# 3. CALCULO DA DISTANCIA DE UMA ROTA
# ============================================================

def calcular_distancia_rota(ordem, ecopontos, distancias):

    sequencia = (
        [base]
        + [ecopontos[i] for i in ordem]
        + [base]
    )

    total = 0

    for origem, destino in zip(
        sequencia[:-1],
        sequencia[1:]
    ):
        total += distancias[(origem, destino)]

    return total


# ============================================================
# 4. ESTRATEGIA 1: ROTA SEQUENCIAL
# ============================================================

def rota_sequencial(ecopontos):

    inicio = perf_counter()

    ordem = list(ecopontos.keys())

    tempo = perf_counter() - inicio

    return ordem, tempo


# ============================================================
# 5. ESTRATEGIA 2: VIZINHO MAIS PROXIMO
# ============================================================

def vizinho_mais_proximo(ecopontos, distancias):

    inicio = perf_counter()

    nao_visitados = list(ecopontos.keys())

    ordem = []
    atual = base

    while nao_visitados:

        proximo = min(
            nao_visitados,
            key=lambda i: distancias[
                (atual, ecopontos[i])
            ]
        )

        ordem.append(proximo)
        atual = ecopontos[proximo]

        nao_visitados.remove(proximo)

    tempo = perf_counter() - inicio

    return ordem, tempo


# ============================================================
# 6. ESTRATEGIA 3: HELD-KARP (SOLUCAO OTIMA)
# ============================================================

def held_karp(ecopontos, distancias):

    inicio = perf_counter()

    ids = list(ecopontos.keys())
    quantidade = len(ids)

    dp = {}

    # Inicializacao: base ate cada ecoponto
    for i, id_ponto in enumerate(ids):

        mascara = 1 << i

        dp[(mascara, i)] = (
            distancias[(base, ecopontos[id_ponto])],
            None
        )

    # Calcula os estados da programacao dinamica
    for tamanho in range(2, quantidade + 1):

        for grupo in combinations(range(quantidade), tamanho):

            mascara = sum(1 << i for i in grupo)

            for ultimo in grupo:

                mascara_anterior = mascara ^ (1 << ultimo)

                melhor_custo = float("inf")
                melhor_anterior = None

                for anterior in grupo:

                    if anterior == ultimo:
                        continue

                    custo = (
                        dp[(mascara_anterior, anterior)][0]
                        + distancias[
                            (
                                ecopontos[ids[anterior]],
                                ecopontos[ids[ultimo]]
                            )
                        ]
                    )

                    if custo < melhor_custo:

                        melhor_custo = custo
                        melhor_anterior = anterior

                dp[(mascara, ultimo)] = (
                    melhor_custo,
                    melhor_anterior
                )

    # Escolhe o melhor retorno para a base
    mascara_completa = (1 << quantidade) - 1

    melhor_custo = float("inf")
    ultimo_escolhido = None

    for ultimo in range(quantidade):

        custo = (
            dp[(mascara_completa, ultimo)][0]
            + distancias[
                (ecopontos[ids[ultimo]], base)
            ]
        )

        if custo < melhor_custo:

            melhor_custo = custo
            ultimo_escolhido = ultimo

    # Reconstrucao da rota
    ordem_indices = []

    mascara = mascara_completa
    atual = ultimo_escolhido

    while atual is not None:

        ordem_indices.append(atual)

        _, anterior = dp[(mascara, atual)]

        mascara ^= 1 << atual
        atual = anterior

    ordem_indices.reverse()

    ordem = [ids[i] for i in ordem_indices]

    tempo = perf_counter() - inicio

    return ordem, tempo, melhor_custo


# ============================================================
# 7. EXECUCAO DOS EXPERIMENTOS
# ============================================================

resultados = {}

print("\n========================================")
print("       RESULTADOS DOS EXPERIMENTOS")
print("========================================")

for nome, ecopontos in cenarios.items():

    # Pre-processamento dos caminhos com A*
    inicio_a = perf_counter()

    distancias = calcular_distancias(ecopontos)

    tempo_a = perf_counter() - inicio_a

    # Estratégia 1: sequencial
    ordem_seq, tempo_seq = rota_sequencial(ecopontos)

    distancia_seq = calcular_distancia_rota(
        ordem_seq, ecopontos, distancias
    )

    # Estratégia 2: vizinho mais próximo
    ordem_viz, tempo_viz = vizinho_mais_proximo(
        ecopontos, distancias
    )

    distancia_viz = calcular_distancia_rota(
        ordem_viz, ecopontos, distancias
    )

    # Estratégia 3: Held-Karp
    ordem_otima, tempo_otimo, distancia_otima = held_karp(
        ecopontos, distancias
    )

    # Economia percentual
    economia_viz = (
        (distancia_seq - distancia_viz)
        / distancia_seq
    ) * 100

    economia_otima = (
        (distancia_seq - distancia_otima)
        / distancia_seq
    ) * 100

    resultados[nome] = {
        "quantidade": len(ecopontos),
        "sequencial": distancia_seq,
        "vizinho": distancia_viz,
        "otima": distancia_otima,
        "tempo_a": tempo_a,
        "tempo_seq": tempo_seq,
        "tempo_viz": tempo_viz,
        "tempo_otimo": tempo_otimo,
        "economia_viz": economia_viz,
        "economia_otima": economia_otima,
        "ordem_otima": ordem_otima,
        "ecopontos": ecopontos,
        "distancias": distancias
    }

    print(f"\nCENARIO: {nome}")
    print(f"Ecopontos: {len(ecopontos)}")

    print(f"Rota sequencial: {distancia_seq:.1f}")
    print(f"Vizinho mais proximo: {distancia_viz:.1f}")
    print(f"Rota otima: {distancia_otima:.1f}")

    print(f"Economia vizinho mais proximo: {economia_viz:.2f}%")
    print(f"Economia rota otima: {economia_otima:.2f}%")

    print(f"Tempo A*: {tempo_a:.6f} segundos")
    print(f"Tempo vizinho mais proximo: {tempo_viz:.6f} segundos")
    print(f"Tempo Held-Karp: {tempo_otimo:.6f} segundos")

    print("Ordem otima:", ordem_otima)


# ============================================================
# 8. GRAFICO 1: COMPARACAO DAS DISTANCIAS
# ============================================================

nomes = list(resultados.keys())

sequencial = [
    resultados[n]["sequencial"] for n in nomes
]

vizinho = [
    resultados[n]["vizinho"] for n in nomes
]

otima = [
    resultados[n]["otima"] for n in nomes
]

x = range(len(nomes))
largura = 0.25

plt.figure(figsize=(10, 6))

plt.bar(
    [i - largura for i in x],
    sequencial,
    largura,
    label="Sequencial"
)

plt.bar(
    x,
    vizinho,
    largura,
    label="Vizinho mais proximo"
)

plt.bar(
    [i + largura for i in x],
    otima,
    largura,
    label="A* + Held-Karp"
)

plt.xticks(list(x), nomes)
plt.ylabel("Distancia total")
plt.xlabel("Cenarios")
plt.title("Comparacao da distancia percorrida")
plt.legend()
plt.grid(axis="y", alpha=0.3)

plt.tight_layout()
plt.show()


# ============================================================
# 9. GRAFICO 2: ECONOMIA DE DISTANCIA
# ============================================================

economia = [
    resultados[n]["economia_otima"] for n in nomes
]

plt.figure(figsize=(9, 5))

plt.plot(
    nomes,
    economia,
    marker="o",
    linewidth=2
)

plt.ylabel("Economia (%)")
plt.xlabel("Cenarios")
plt.title("Reducao de distancia com a rota otima")
plt.grid(alpha=0.3)

for i, valor in enumerate(economia):
    plt.annotate(
        f"{valor:.1f}%",
        (i, valor),
        xytext=(0, 9),
        textcoords="offset points",
        ha="center"
    )

plt.tight_layout()
plt.show()


# ============================================================
# 10. GRAFICO 3: TEMPO DE EXECUCAO
# ============================================================

tempos_vizinho = [
    resultados[n]["tempo_viz"] for n in nomes
]

tempos_otimo = [
    resultados[n]["tempo_otimo"] for n in nomes
]

plt.figure(figsize=(9, 5))

plt.plot(
    nomes,
    tempos_vizinho,
    marker="o",
    label="Vizinho mais proximo"
)

plt.plot(
    nomes,
    tempos_otimo,
    marker="o",
    label="Held-Karp"
)

plt.ylabel("Tempo (segundos)")
plt.xlabel("Cenarios")
plt.title("Comparacao do tempo de execucao")
plt.legend()
plt.grid(alpha=0.3)

plt.tight_layout()
plt.show()


# ============================================================
# 11. VISUALIZACAO DAS 9 ROTAS
# ============================================================

def reconstruir_rota(ordem, ecopontos):
    """Monta o caminho completo da base, passando pelos ecopontos e voltando."""
    sequencia = (
        [base]
        + [ecopontos[i] for i in ordem]
        + [base]
    )

    rota_completa = []

    for origem, destino in zip(sequencia[:-1], sequencia[1:]):
        caminho = nx.astar_path(
            G,
            origem,
            destino,
            heuristic=heuristica,
            weight="weight"
        )

        if not rota_completa:
            rota_completa.extend(caminho)
        else:
            rota_completa.extend(caminho[1:])

    return rota_completa


# Para cada cenário, desenha as três estratégias lado a lado.
for nome, dados in resultados.items():

    ecopontos = dados["ecopontos"]
    distancias = dados["distancias"]

    # Recupera a ordem de visita de cada estratégia.
    ordem_sequencial = list(ecopontos.keys())
    ordem_vizinho, _ = vizinho_mais_proximo(ecopontos, distancias)
    ordem_otima = dados["ordem_otima"]

    estrategias = [
        ("Sequencial", ordem_sequencial, dados["sequencial"]),
        ("Vizinho mais próximo", ordem_vizinho, dados["vizinho"]),
        ("Held-Karp (ótima)", ordem_otima, dados["otima"])
    ]

    fig, eixos = plt.subplots(1, 3, figsize=(19, 6))

    for ax, (titulo, ordem, distancia_total) in zip(eixos, estrategias):

        rota_completa = reconstruir_rota(ordem, ecopontos)
        arestas_rota = list(zip(rota_completa[:-1], rota_completa[1:]))

        # Desenha todas as ruas do mapa.
        nx.draw_networkx_edges(
            G, pos,
            ax=ax,
            edge_color="lightgray",
            width=1.2
        )

        # Desenha os cruzamentos.
        nx.draw_networkx_nodes(
            G, pos,
            ax=ax,
            node_color="white",
            edgecolors="gray",
            node_size=65
        )

        # Destaca o caminho percorrido.
        nx.draw_networkx_edges(
            G, pos,
            edgelist=arestas_rota,
            ax=ax,
            edge_color="blue",
            width=2.5
        )

        # Destaca os ecopontos.
        nx.draw_networkx_nodes(
            G, pos,
            nodelist=list(ecopontos.values()),
            ax=ax,
            node_color="orange",
            edgecolors="black",
            node_size=350
        )

        # Destaca a base.
        nx.draw_networkx_nodes(
            G, pos,
            nodelist=[base],
            ax=ax,
            node_color="green",
            edgecolors="black",
            node_size=500
        )

        # Numera os ecopontos.
        rotulos = {
            local: str(numero)
            for numero, local in ecopontos.items()
        }

        nx.draw_networkx_labels(
            G, pos,
            labels=rotulos,
            ax=ax,
            font_weight="bold",
            font_size=9
        )

        # Mostra a ordem em que os ecopontos são visitados.
        for visita, numero in enumerate(ordem, start=1):
            x, y = ecopontos[numero]
            ax.annotate(
                f"Visita {visita}",
                (x, y),
                xytext=(0, 13),
                textcoords="offset points",
                ha="center",
                fontsize=7
            )

        ax.set_title(
            f"{titulo}\nDistância: {distancia_total:.1f} unidades"
        )
        ax.set_aspect("equal")
        ax.axis("off")

    fig.suptitle(
        f"Cenário {nome} — comparação das três rotas",
        fontsize=14
    )
    plt.tight_layout()
    plt.show()
