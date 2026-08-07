"""Візуалізація обходів бінарного дерева в глибину та в ширину."""

from __future__ import annotations

from collections import deque
import heapq
from pathlib import Path
import uuid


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


def collect_layout(node: Node | None, pos: dict[str, tuple[float, float]],
                   edges: list[tuple[str, str]], x: float = 0, y: float = 0,
                   layer: int = 1) -> None:
    """Збирає координати та ребра для візуалізації дерева."""
    if node is None:
        return

    pos[node.id] = (x, y)
    if node.left is not None:
        edges.append((node.id, node.left.id))
        collect_layout(node.left, pos, edges, x - 1 / 2**layer, y - 1, layer + 1)
    if node.right is not None:
        edges.append((node.id, node.right.id))
        collect_layout(node.right, pos, edges, x + 1 / 2**layer, y - 1, layer + 1)


def depth_first_search(root: Node | None) -> list[Node]:
    """Повертає порядок обходу дерева в глибину за допомогою стека."""
    if root is None:
        return []

    order = []
    stack = [root]
    while stack:
        node = stack.pop()
        order.append(node)

        if node.right is not None:
            stack.append(node.right)
        if node.left is not None:
            stack.append(node.left)

    return order


def breadth_first_search(root: Node | None) -> list[Node]:
    """Повертає порядок обходу дерева в ширину за допомогою черги."""
    if root is None:
        return []

    order = []
    queue = deque([root])
    while queue:
        node = queue.popleft()
        order.append(node)

        if node.left is not None:
            queue.append(node.left)
        if node.right is not None:
            queue.append(node.right)

    return order


def generate_colors(count: int) -> list[str]:
    """Створює послідовну палітру від темного до світлого кольору."""
    if count == 0:
        return []

    palette = [
        (92, 11, 35),
        (193, 60, 74),
        (246, 193, 162),
    ]
    colors = []
    for index in range(count):
        position = index / max(count - 1, 1) * (len(palette) - 1)
        left_index = int(position)
        right_index = min(left_index + 1, len(palette) - 1)
        ratio = position - left_index
        red = round(palette[left_index][0] + (palette[right_index][0] - palette[left_index][0]) * ratio)
        green = round(palette[left_index][1] + (palette[right_index][1] - palette[left_index][1]) * ratio)
        blue = round(palette[left_index][2] + (palette[right_index][2] - palette[left_index][2]) * ratio)
        colors.append(f"#{red:02X}{green:02X}{blue:02X}")
    return colors


def get_text_color(color: str) -> str:
    """Добирає контрастний колір підпису для кольору вузла."""
    red = int(color[1:3], 16)
    green = int(color[3:5], 16)
    blue = int(color[5:7], 16)
    brightness = (red * 299 + green * 587 + blue * 114) / 1000
    return "#111111" if brightness > 150 else "#FFFFFF"


def color_nodes(order: list[Node]) -> dict[str, int]:
    """Призначає вузлам кольори та повертає номери їхнього відвідування."""
    visit_numbers = {}
    for index, (node, color) in enumerate(zip(order, generate_colors(len(order)))):
        node.color = color
        visit_numbers[node.id] = index + 1
    return visit_numbers


def save_svg(root: Node, visit_numbers: dict[str, int], title: str, filename: str) -> Path:
    """Зберігає кольорову візуалізацію обходу у SVG-файлі."""
    pos: dict[str, tuple[float, float]] = {}
    edges: list[tuple[str, str]] = []
    collect_layout(root, pos, edges)
    nodes: dict[str, Node] = {}
    stack = [root]
    while stack:
        node = stack.pop()
        nodes[node.id] = node
        if node.right is not None:
            stack.append(node.right)
        if node.left is not None:
            stack.append(node.left)

    scale, offset_x, offset_y = 320, 500, 90
    lines = "\n".join(
        f'<line x1="{offset_x + pos[first][0] * scale}" '
        f'y1="{offset_y - pos[first][1] * 110}" '
        f'x2="{offset_x + pos[second][0] * scale}" '
        f'y2="{offset_y - pos[second][1] * 110}" />'
        for first, second in edges
    )
    circles = "\n".join(
        f'<circle cx="{offset_x + x * scale}" cy="{offset_y - y * 110}" '
        f'r="28" fill="{nodes[node_id].color}" />\n'
        f'<text fill="{get_text_color(nodes[node_id].color)}" x="{offset_x + x * scale}" y="{offset_y - y * 110 - 4}">{nodes[node_id].val}</text>\n'
        f'<text fill="{get_text_color(nodes[node_id].color)}" x="{offset_x + x * scale}" y="{offset_y - y * 110 + 15}">#{visit_numbers[node_id]}</text>'
        for node_id, (x, y) in pos.items()
    )
    content = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="700">
<rect width="100%" height="100%" fill="white" />
<text x="500" y="35" class="title">{title}</text>
<g stroke="#555" stroke-width="2">{lines}</g>
<g stroke="#203040" stroke-width="2">{circles}</g>
<style>text {{ stroke: none; text-anchor: middle; font: 14px sans-serif; }} .title {{ fill: #111; font-size: 20px; font-weight: bold; }}</style>
</svg>'''
    output_path = Path(__file__).with_name(filename)
    output_path.write_text(content, encoding="utf-8")
    return output_path


def draw_traversal(root: Node | None, order: list[Node], title: str, filename: str) -> None:
    """Візуалізує обхід дерева з кольорами та номерами відвідування."""
    if root is None:
        return

    visit_numbers = color_nodes(order)
    try:
        import matplotlib.pyplot as plt
        import networkx as nx
    except ImportError:
        output_path = save_svg(root, visit_numbers, title, filename)
        print(f"{title} збережено у файлі: {output_path}")
        return

    tree = nx.DiGraph()
    pos = {root.id: (0, 0)}
    edges: list[tuple[str, str]] = []
    collect_layout(root, pos, edges)
    for node in order:
        tree.add_node(node.id, color=node.color, label=f"{node.val}\n#{visit_numbers[node.id]}")
    tree.add_edges_from(edges)

    plt.figure(figsize=(10, 6))
    colors = [data["color"] for _, data in tree.nodes(data=True)]
    nx.draw(tree, pos=pos, arrows=False, node_size=1900,
            node_color=colors, font_weight="bold")
    for node in order:
        x, y = pos[node.id]
        plt.text(x, y, f"{node.val}\n#{visit_numbers[node.id]}",
                 color=get_text_color(node.color), ha="center", va="center",
                 fontweight="bold")
    plt.title(title)
    plt.show()


def main() -> None:
    """Створює дерево купи та показує результати обох обходів."""
    values = [15, 3, 17, 8, 10, 1, 6, 12]
    heap = build_min_heap(values)

    dfs_root = build_tree_from_heap(heap)
    dfs_order = depth_first_search(dfs_root)
    print("DFS:", [node.val for node in dfs_order])
    draw_traversal(dfs_root, dfs_order, "Обхід у глибину (DFS)", "task05_dfs.svg")

    bfs_root = build_tree_from_heap(heap)
    bfs_order = breadth_first_search(bfs_root)
    print("BFS:", [node.val for node in bfs_order])
    draw_traversal(bfs_root, bfs_order, "Обхід у ширину (BFS)", "task05_bfs.svg")


if __name__ == "__main__":
    main()
