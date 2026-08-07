"""Побудова та візуалізація бінарної мінімальної купи."""

from __future__ import annotations

import heapq
import uuid
from pathlib import Path
from xml.sax.saxutils import escape


class Node:
    """Вузол бінарного дерева."""

    def __init__(self, key: int, color: str = "skyblue") -> None:
        self.left: Node | None = None
        self.right: Node | None = None
        self.val = key
        self.color = color
        self.id = str(uuid.uuid4())


def build_min_heap(values: list[int]) -> list[int]:
    """Повертає копію значень, організовану як мінімальна купа."""
    heap = values.copy()
    heapq.heapify(heap)
    return heap


def build_tree_from_heap(heap: list[int]) -> Node | None:
    """Створює повне бінарне дерево за масивом бінарної купи."""
    if not heap:
        return None

    nodes = [Node(value) for value in heap]
    for index, node in enumerate(nodes):
        left_index = 2 * index + 1
        right_index = 2 * index + 2

        if left_index < len(nodes):
            node.left = nodes[left_index]
        if right_index < len(nodes):
            node.right = nodes[right_index]

    return nodes[0]


def add_edges(graph: object, node: Node | None, pos: dict[str, tuple[float, float]],
              x: float = 0, y: float = 0, layer: int = 1) -> None:
    """Рекурсивно додає вузли, ребра та координати до графа."""
    if node is None:
        return

    graph.add_node(node.id, color=node.color, label=node.val)
    if node.left is not None:
        graph.add_edge(node.id, node.left.id)
        left_x = x - 1 / 2**layer
        pos[node.left.id] = (left_x, y - 1)
        add_edges(graph, node.left, pos, left_x, y - 1, layer + 1)
    if node.right is not None:
        graph.add_edge(node.id, node.right.id)
        right_x = x + 1 / 2**layer
        pos[node.right.id] = (right_x, y - 1)
        add_edges(graph, node.right, pos, right_x, y - 1, layer + 1)


def collect_layout(node: Node | None, pos: dict[str, tuple[float, float]],
                   edges: list[tuple[str, str]], x: float = 0, y: float = 0,
                   layer: int = 1) -> None:
    """Збирає координати та ребра для SVG-візуалізації."""
    if node is None:
        return

    pos[node.id] = (x, y)
    if node.left is not None:
        edges.append((node.id, node.left.id))
        collect_layout(node.left, pos, edges, x - 1 / 2**layer, y - 1, layer + 1)
    if node.right is not None:
        edges.append((node.id, node.right.id))
        collect_layout(node.right, pos, edges, x + 1 / 2**layer, y - 1, layer + 1)


def save_svg(root: Node) -> Path:
    """Зберігає візуалізацію дерева у SVG без зовнішніх бібліотек."""
    pos: dict[str, tuple[float, float]] = {}
    edges: list[tuple[str, str]] = []
    collect_layout(root, pos, edges)
    node_by_id: dict[str, Node] = {}

    def collect_nodes(node: Node | None) -> None:
        """Зберігає вузли у словнику за їхніми ідентифікаторами."""
        if node is None:
            return
        node_by_id[node.id] = node
        collect_nodes(node.left)
        collect_nodes(node.right)

    collect_nodes(root)
    scale = 320
    width, height = 1000, 650
    offset_x, offset_y = width / 2, 80
    lines = "\n".join(
        f'<line x1="{offset_x + pos[first][0] * scale}" '
        f'y1="{offset_y - pos[first][1] * 110}" '
        f'x2="{offset_x + pos[second][0] * scale}" '
        f'y2="{offset_y - pos[second][1] * 110}" />'
        for first, second in edges
    )
    circles = "\n".join(
        f'<circle cx="{offset_x + x * scale}" cy="{offset_y - y * 110}" r="25" />'
        f'<text x="{offset_x + x * scale}" y="{offset_y - y * 110 + 6}">'
        f'{escape(str(node_by_id[node_id].val))}</text>'
        for node_id, (x, y) in pos.items()
    )
    content = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">
<rect width="100%" height="100%" fill="white" />
<g stroke="#555" stroke-width="2">{lines}</g>
<g fill="skyblue" stroke="#2d6a8e" stroke-width="2">{circles}</g>
<style>text {{ fill: #111; stroke: none; text-anchor: middle; font: 16px sans-serif; }}</style>
</svg>'''
    output_path = Path(__file__).with_name("task04.svg")
    output_path.write_text(content, encoding="utf-8")
    return output_path


def draw_heap(root: Node | None) -> None:
    """Візуалізує дерево купи у вікні або зберігає його як SVG."""
    if root is None:
        print("Неможливо візуалізувати порожню купу.")
        return

    try:
        import matplotlib.pyplot as plt
        import networkx as nx
    except ImportError:
        output_path = save_svg(root)
        print(f"Візуалізацію збережено у файлі: {output_path}")
        return

    tree = nx.DiGraph()
    pos = {root.id: (0, 0)}
    add_edges(tree, root, pos)
    colors = [data["color"] for _, data in tree.nodes(data=True)]
    labels = {node_id: data["label"] for node_id, data in tree.nodes(data=True)}

    plt.figure(figsize=(10, 6))
    nx.draw(tree, pos=pos, labels=labels, arrows=False, node_size=1800,
            node_color=colors, font_weight="bold")
    plt.title("Візуалізація бінарної мінімальної купи")
    plt.show()


def main() -> None:
    """Створює приклад купи та запускає її візуалізацію."""
    values = [15, 3, 17, 8, 10, 1, 6, 12]
    heap = build_min_heap(values)
    print(f"Масив мінімальної купи: {heap}")
    draw_heap(build_tree_from_heap(heap))


if __name__ == "__main__":
    main()
