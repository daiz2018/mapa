import requests
import time
import math
import heapq
from typing import Dict, List, Tuple, Optional
from functools import lru_cache

class Grafo:
    def __init__(self):
        self.aristas = {}
    
    def agregar_arista(self, origen, destino, peso):
        if origen not in self.aristas:
            self.aristas[origen] = {}
        if destino not in self.aristas:
            self.aristas[destino] = {}
        self.aristas[origen][destino] = peso
        self.aristas[destino][origen] = peso

@lru_cache(maxsize=128)
def obtener_coordenadas(ciudad):
    url = f"https://nominatim.openstreetmap.org/search?q={ciudad},Colombia&format=json"
    try:
        response = requests.get(url, headers={'User-Agent': 'Python'}, timeout=10)
        data = response.json()
        return (float(data[0]['lat']), float(data[0]['lon'])) if data else None
    except:
        return None

def obtener_distancia_osrm(coord1, coord2):
    try:
        url = f"http://router.project-osrm.org/route/v1/driving/{coord1[1]},{coord1[0]};{coord2[1]},{coord2[0]}?overview=false"
        response = requests.get(url, timeout=10)
        data = response.json()
        return data['routes'][0]['distance'] / 1000 if data.get('routes') else None
    except:
        return None

@lru_cache(maxsize=128)
def distancia_haversine(coord1, coord2):
    R = 6371
    lat1, lon1 = math.radians(coord1[0]), math.radians(coord1[1])
    lat2, lon2 = math.radians(coord2[0]), math.radians(coord2[1])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

def tsp_vecino_mas_cercano(grafo, nodos):
    if len(nodos) <= 1:
        return 0, nodos
    
    nodos_restantes = set(nodos)
    ruta = [nodos[0]]
    nodos_restantes.remove(nodos[0])
    distancia_total = 0
    
    while nodos_restantes:
        ultimo = ruta[-1]
        vecino_cercano = min(nodos_restantes, key=lambda v: grafo.aristas[ultimo].get(v, float('inf')))
        distancia_total += grafo.aristas[ultimo][vecino_cercano]
        ruta.append(vecino_cercano)
        nodos_restantes.remove(vecino_cercano)
    
    return distancia_total, ruta

def buscar_mejor_ruta(grafo, origen, destino, paradas):
    todos_lugares = [origen] + paradas + [destino]
    return tsp_vecino_mas_cercano(grafo, todos_lugares)

print("=== CALCULADOR DE RUTAS OPTIMAS ===")
origen = input("Ciudad ORIGEN: ").strip()
destino = input("Ciudad DESTINO: ").strip()

paradas = []
while True:
    p = input("Parada intermedia (o 'fin'): ").strip()
    if p.lower() == 'fin':
        break
    if p and p not in paradas:
        paradas.append(p)

print("\nCalculando mejor ruta...")

# Obtener coordenadas
coordenadas = {}
for lugar in set([origen] + paradas + [destino]):
    coord = obtener_coordenadas(lugar)
    if coord:
        coordenadas[lugar] = coord
    time.sleep(0.5)

# Crear grafo
grafo = Grafo()
lugares_unicos = list(coordenadas.keys())

for i, a in enumerate(lugares_unicos):
    for j, b in enumerate(lugares_unicos):
        if i < j:
            distancia = obtener_distancia_osrm(coordenadas[a], coordenadas[b])
            if distancia is None:
                distancia = distancia_haversine(coordenadas[a], coordenadas[b])
            grafo.agregar_arista(a, b, distancia)
            time.sleep(0.2)

# Calcular ruta óptima
distancia, ruta = buscar_mejor_ruta(grafo, origen, destino, paradas)

print("\n" + "="*40)
print(" RUTA OPTIMA ENCONTRADA")
print("="*40)
print(f" Ruta: {' → '.join(ruta)}")
print(f" Distancia total: {distancia:.2f} km")
print("="*40)