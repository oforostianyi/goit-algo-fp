"""Пошук найкоротших шляхів у зваженому графі алгоритмом Дейкстри."""

from __future__ import annotations

import heapq
from collections import defaultdict
from math import inf
from typing import DefaultDict


class Graph:
    """Неорієнтований зважений граф зі списками суміжності."""

    def __init__(self) -> None:
        self.adjacency: DefaultDict[str, list[tuple[str, float]]] = defaultdict(list)

    def add_edge(self, first: str, second: str, weight: float) -> None:
        """Додає ребро з невід'ємною вагою між двома вершинами."""
        if weight < 0:
            raise ValueError("Алгоритм Дейкстри не працює з від'ємними вагами.")

        self.adjacency[first].append((second, weight))
        self.adjacency[second].append((first, weight))

    def dijkstra(self, start: str) -> tuple[dict[str, float], dict[str, str | None]]:
        """Повертає найкоротші відстані та попередні вершини для маршрутів."""
        if start not in self.adjacency:
            raise ValueError("Початкова вершина відсутня у графі.")

        distances = {vertex: inf for vertex in self.adjacency}
        previous: dict[str, str | None] = {vertex: None for vertex in self.adjacency}
        distances[start] = 0
        heap: list[tuple[float, str]] = [(0, start)]

        while heap:
            current_distance, current_vertex = heapq.heappop(heap)

            if current_distance > distances[current_vertex]:
                continue

            for neighbor, weight in self.adjacency[current_vertex]:
                new_distance = current_distance + weight
                if new_distance < distances[neighbor]:
                    distances[neighbor] = new_distance
                    previous[neighbor] = current_vertex
                    heapq.heappush(heap, (new_distance, neighbor))

        return distances, previous

    @staticmethod
    def get_path(previous: dict[str, str | None], target: str) -> list[str]:
        """Відновлює шлях до заданої вершини за словником попередників."""
        path = []
        current: str | None = target

        while current is not None:
            path.append(current)
            current = previous[current]

        return list(reversed(path))


def main() -> None:
    """Створює приклад графа та виводить найкоротші шляхи з вершини A."""
    graph = Graph()
    edges = [
        ("A", "B", 4),
        ("A", "C", 2),
        ("B", "C", 1),
        ("B", "D", 5),
        ("C", "D", 8),
        ("C", "E", 10),
        ("D", "E", 2),
        ("D", "F", 6),
        ("E", "F", 3),
    ]

    for first, second, weight in edges:
        graph.add_edge(first, second, weight)

    start = "A"
    distances, previous = graph.dijkstra(start)
    print(f"Найкоротші шляхи з вершини {start}:")

    for vertex in sorted(distances):
        path = " -> ".join(Graph.get_path(previous, vertex))
        print(f"До {vertex}: відстань {distances[vertex]}, маршрут {path}")


if __name__ == "__main__":
    main()
