import osmnx as ox
import networkx as nx
import heapq
from geopy.distance import geodesic
import time
import matplotlib.pyplot as plt

# Função para obter o grafo da cidade a partir do OpenStreetMap
def obter_grafo(cidade):
    grafo = ox.graph_from_place(cidade, network_type='drive')
    return grafo

# Heurística Euclidiana: distância em linha reta entre dois pontos, calculada
# sobre o grafo projetado (coordenadas em metros) para ser comparável em
# unidade com o custo g(n), que também está em metros ('length' das arestas)
def heuristica_euclidiana(nodo_atual, nodo_destino, grafo):
    x1, y1 = grafo.nodes[nodo_atual]['x'], grafo.nodes[nodo_atual]['y']
    x2, y2 = grafo.nodes[nodo_destino]['x'], grafo.nodes[nodo_destino]['y']
    return ((x1 - x2) ** 2 + (y1 - y2) ** 2) ** 0.5

# Heurística Haversine: distância considerando a curvatura da Terra
def heuristica_haversine(nodo_atual, nodo_destino, grafo):
    lat1, lon1 = grafo.nodes[nodo_atual]['y'], grafo.nodes[nodo_atual]['x']
    lat2, lon2 = grafo.nodes[nodo_destino]['y'], grafo.nodes[nodo_destino]['x']
    return geodesic((lat1, lon1), (lat2, lon2)).meters

# Implementação do algoritmo A*
def a_star(grafo, origem, destino, heuristica):
    # Fila de prioridade para armazenar os nós a serem explorados
    fila_prioridade = []
    heapq.heappush(fila_prioridade, (0, origem))
    
    # Dicionário para armazenar o caminho percorrido
    caminho = {origem: None}
    
    # Dicionário para armazenar o custo acumulado até cada nó
    custo_g = {origem: 0}

    # Conjunto de nós já finalizados (fechados), para não reprocessar
    # o mesmo nó várias vezes quando ele aparece repetido na fila
    visitados = set()

    # Contador de nós explorados
    nos_explorados = 0

    while fila_prioridade:
        # Remove o nó com menor custo f(n) da fila de prioridade
        _, nodo_atual = heapq.heappop(fila_prioridade)

        # Ignora entradas obsoletas: o nó já foi finalizado com um custo melhor
        if nodo_atual in visitados:
            continue
        visitados.add(nodo_atual)
        nos_explorados += 1

        # Verifica se chegou ao destino
        if nodo_atual == destino:
            caminho_final = []
            while nodo_atual is not None:
                caminho_final.append(nodo_atual)
                nodo_atual = caminho[nodo_atual]
            return caminho_final[::-1], nos_explorados  # Retorna o caminho e o número de nós explorados

        # Exploração dos vizinhos do nó atual
        for vizinho in grafo.neighbors(nodo_atual):
            if vizinho in visitados:
                continue
            distancia = grafo[nodo_atual][vizinho][0]['length']  # Distância entre os nós
            novo_custo = custo_g[nodo_atual] + distancia  # Atualiza o custo g(n)

            # Se o vizinho não foi visitado ou se encontramos um caminho mais curto
            if vizinho not in custo_g or novo_custo < custo_g[vizinho]:
                custo_g[vizinho] = novo_custo
                prioridade = novo_custo + heuristica(vizinho, destino, grafo)  # f(n) = g(n) + h(n)
                heapq.heappush(fila_prioridade, (prioridade, vizinho))
                caminho[vizinho] = nodo_atual  # Armazena o caminho percorrido

    return None, nos_explorados  # Retorna None e a contagem de nós explorados

# Função para visualizar a rota encontrada no mapa
def visualizar_rota(grafo, rota):
    fig, ax = ox.plot_graph_route(grafo, rota, route_linewidth=6, node_size=50, show=False, close=False)
    plt.show()

# Definição da cidade
cidade = "Fortaleza, Brazil"
grafo = obter_grafo(cidade)

# Versão projetada do grafo (coordenadas x/y em metros, não em graus).
# Os IDs dos nós e o atributo 'length' das arestas são preservados pela
# projeção, então ela pode ser usada apenas para calcular a heurística
# Euclidiana em unidade compatível com o custo g(n)
grafo_projetado = ox.project_graph(grafo)

# Definição dos pontos de origem e destino para 3 percursos específicos
# Shopping Rio Mar para Faculdade Unifor
origem1 = ox.distance.nearest_nodes(grafo, X=-38.4790, Y=-3.7580)  # Coordenadas do Shopping Rio Mar
destino1 = ox.distance.nearest_nodes(grafo, X=-38.5565, Y=-3.7255)  # Coordenadas da Faculdade Unifor

# Shopping Iguatemi para Shopping Benfica
origem2 = ox.distance.nearest_nodes(grafo, X=-38.4992, Y=-3.7709)  # Coordenadas do Shopping Iguatemi
destino2 = ox.distance.nearest_nodes(grafo, X=-38.5023, Y=-3.7586)  # Coordenadas do Shopping Benfica

# Início da Beira Mar até o final da Beira Mar
origem3 = ox.distance.nearest_nodes(grafo, X=-38.5105, Y=-3.7180)  # Coordenadas do início da Beira Mar
destino3 = ox.distance.nearest_nodes(grafo, X=-38.5250, Y=-3.7425)  # Coordenadas do final da Beira Mar

# Execução do algoritmo A* com heurística Euclidiana para os 3 percursos
# (usa o grafo projetado para que a heurística esteja em metros, mesma
# unidade do custo g(n))
inicio = time.time()
rota_euclidiana1, nos_euclidiana1 = a_star(grafo_projetado, origem1, destino1, heuristica_euclidiana)
tempo_euclidiana1 = time.time() - inicio

inicio = time.time()
rota_euclidiana2, nos_euclidiana2 = a_star(grafo_projetado, origem2, destino2, heuristica_euclidiana)
tempo_euclidiana2 = time.time() - inicio

inicio = time.time()
rota_euclidiana3, nos_euclidiana3 = a_star(grafo_projetado, origem3, destino3, heuristica_euclidiana)
tempo_euclidiana3 = time.time() - inicio

# Execução do algoritmo A* com heurística Haversine para os 3 percursos
inicio = time.time()
rota_haversine1, nos_haversine1 = a_star(grafo, origem1, destino1, heuristica_haversine)
tempo_haversine1 = time.time() - inicio

inicio = time.time()
rota_haversine2, nos_haversine2 = a_star(grafo, origem2, destino2, heuristica_haversine)
tempo_haversine2 = time.time() - inicio

inicio = time.time()
rota_haversine3, nos_haversine3 = a_star(grafo, origem3, destino3, heuristica_haversine)
tempo_haversine3 = time.time() - inicio

# Comparação de desempenho entre as heurísticas para os 3 percursos
print(f"Tempo (Euclidiana 1): {tempo_euclidiana1:.4f} s | Nós explorados 1: {nos_euclidiana1}")
print(f"Tempo (Euclidiana 2): {tempo_euclidiana2:.4f} s | Nós explorados 2: {nos_euclidiana2}")
print(f"Tempo (Euclidiana 3): {tempo_euclidiana3:.4f} s | Nós explorados 3: {nos_euclidiana3}")

print(f"Tempo (Haversine 1): {tempo_haversine1:.4f} s | Nós explorados 1: {nos_haversine1}")
print(f"Tempo (Haversine 2): {tempo_haversine2:.4f} s | Nós explorados 2: {nos_haversine2}")
print(f"Tempo (Haversine 3): {tempo_haversine3:.4f} s | Nós explorados 3: {nos_haversine3}")

# Visualização das rotas encontradas
visualizar_rota(grafo, rota_haversine1)
visualizar_rota(grafo, rota_haversine2)
visualizar_rota(grafo, rota_haversine3)
