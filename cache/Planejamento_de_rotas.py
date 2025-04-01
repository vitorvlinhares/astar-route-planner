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

# Heurística Euclidiana: distância em linha reta entre dois pontos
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
    
    # Contador de nós explorados
    nos_explorados = 0
    
    while fila_prioridade:
        # Remove o nó com menor custo f(n) da fila de prioridade
        _, nodo_atual = heapq.heappop(fila_prioridade)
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

# Seleção de pontos de origem e destino (exemplo aleatório)
origem = list(grafo.nodes())[10]
destino = list(grafo.nodes())[100]

# Execução do algoritmo A* com heurística Euclidiana
inicio = time.time()
rota_euclidiana, nos_euclidiana = a_star(grafo, origem, destino, heuristica_euclidiana)
tempo_euclidiana = time.time() - inicio

# Execução do algoritmo A* com heurística Haversine
inicio = time.time()
rota_haversine, nos_haversine = a_star(grafo, origem, destino, heuristica_haversine)
tempo_haversine = time.time() - inicio

# Comparação de desempenho entre as heurísticas
print(f"Tempo (Euclidiana): {tempo_euclidiana:.4f} s | Nós explorados: {nos_euclidiana}")
print(f"Tempo (Haversine): {tempo_haversine:.4f} s | Nós explorados: {nos_haversine}")

# Visualização da rota encontrada
visualizar_rota(grafo, rota_haversine)