# Planejamento de Rotas Inteligente com Busca A*

Projeto que aplica o algoritmo de busca **A\*** sobre o grafo viário real de
Fortaleza (obtido do OpenStreetMap via [OSMnx](https://osmnx.readthedocs.io/))
para encontrar o menor caminho entre pontos de interesse da cidade.

## Propósito

O objetivo principal é comparar o desempenho de duas heurísticas diferentes
usadas para guiar o A*:

- **Euclidiana** — distância em linha reta, calculada sobre o grafo projetado
  (coordenadas em metros).
- **Haversine** — distância geodésica, que considera a curvatura da Terra
  (calculada com `geopy.distance.geodesic`).

O script executa as duas heurísticas em três percursos reais de Fortaleza e
imprime, para cada um, o tempo de execução e o número de nós explorados,
permitindo comparar custo computacional e eficiência de exploração entre elas.

### Percursos avaliados

1. Shopping Rio Mar → Faculdade Unifor
2. Shopping Iguatemi → Shopping Benfica
3. Início da Beira Mar → Final da Beira Mar

## Como funciona

1. `obter_grafo` baixa (ou reaproveita do cache local) o grafo viário de
   Fortaleza para veículos (`network_type='drive'`).
2. `ox.project_graph` gera uma versão do grafo com coordenadas em metros,
   usada apenas para a heurística Euclidiana ficar na mesma unidade do custo
   real das arestas (`length`, em metros).
3. `a_star` implementa a busca A* com fila de prioridade (`heapq`), mantendo
   o custo acumulado `g(n)`, o caminho percorrido e um conjunto de nós já
   finalizados para evitar reprocessamento.
4. Ao final, `visualizar_rota` plota cada rota encontrada sobre o mapa com
   `matplotlib`.

## Requisitos

- Python 3.10+
- Bibliotecas: `osmnx`, `networkx`, `geopy`, `matplotlib`

Instalação:

```bash
pip install osmnx networkx geopy matplotlib
```

## Como executar

```bash
python Planejamento_de_Rotas.py
```

- Na primeira execução, o script baixa os dados do OpenStreetMap para
  Fortaleza (precisa de internet); execuções seguintes reaproveitam o
  cache salvo em `cache/`.
- Ao final, abrem-se 3 janelas de gráfico, uma por percurso — cada uma
  trava a execução até ser fechada manualmente.

### Saída esperada

```
Tempo (Euclidiana 1): 0.0046 s | Nós explorados 1: 1206
Tempo (Euclidiana 2): 0.0006 s | Nós explorados 2: 172
Tempo (Euclidiana 3): 0.0014 s | Nós explorados 3: 495
Tempo (Haversine 1): 0.1098 s | Nós explorados 1: 1201
Tempo (Haversine 2): 0.0153 s | Nós explorados 2: 172
Tempo (Haversine 3): 0.0391 s | Nós explorados 3: 495
```
