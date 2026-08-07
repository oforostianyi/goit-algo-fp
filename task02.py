"""Побудова фрактала «дерево Піфагора» за допомогою рекурсії."""

import argparse
import math
import sys
from pathlib import Path
from typing import Any


LIMIT_MARGIN = 100


def read_depth() -> int:
    """Зчитує та перевіряє додатний рівень рекурсії."""
    while True:
        value = input("Введіть рівень рекурсії (ціле число від 1): ").strip()
        try:
            depth = int(value)
        except ValueError:
            print("Помилка: введіть ціле число.")
            continue

        if depth < 1:
            print("Помилка: рівень рекурсії має бути не меншим за 1.")
            continue

        return depth


def read_renderer() -> str:
    """Зчитує спосіб візуалізації фрактала."""
    while True:
        choice = input(
            "Оберіть спосіб малювання: 1 — SVG, 2 — Turtle [1]: "
        ).strip()
        if choice in {"", "1"}:
            return "svg"
        if choice == "2":
            return "turtle"
        print("Введіть 1 або 2.")


def prepare_recursion_limit(depth: int) -> int:
    """Перевіряє ліміт рекурсії та за потреби пропонує його збільшити."""
    required_limit = depth + LIMIT_MARGIN
    current_limit = sys.getrecursionlimit()

    if required_limit <= current_limit:
        return depth

    print(
        f"Для рівня {depth} потрібен ліміт рекурсії щонайменше {required_limit}, "
        f"а поточний ліміт — {current_limit}."
    )
    print(
        "Збільшення ліміту може спричинити значне споживання пам'яті, "
        "уповільнення роботи або аварійне завершення інтерпретатора "
        "через переповнення системного стека."
    )

    while True:
        answer = input("Збільшити ліміт рекурсії? (Y/N): ").strip().upper()
        if answer == "Y":
            sys.setrecursionlimit(required_limit)
            print(f"Ліміт рекурсії збільшено до {required_limit}.")
            return depth
        if answer == "N":
            print("Введіть інше значення рівня рекурсії.")
            return prepare_recursion_limit(read_depth())
        print("Введіть Y або N.")


def draw_tree(
    lines: list[tuple[float, float, float, float]],
    x: float,
    y: float,
    length: float,
    angle: float,
    depth: int,
) -> None:
    """Рекурсивно формує лінії дерева Піфагора."""
    if depth == 0:
        return

    radians = math.radians(angle)
    next_x = x + length * math.cos(radians)
    next_y = y + length * math.sin(radians)
    lines.append((x, y, next_x, next_y))

    draw_tree(lines, next_x, next_y, length * 0.7, angle + 45, depth - 1)
    draw_tree(lines, next_x, next_y, length * 0.7, angle - 45, depth - 1)


def draw_tree_turtle(pen: Any, length: float, depth: int) -> None:
    """Рекурсивно малює дерево Піфагора засобами черепашкової графіки."""
    if depth == 0:
        return

    pen.forward(length)
    pen.left(45)
    draw_tree_turtle(pen, length * 0.7, depth - 1)
    pen.right(90)
    draw_tree_turtle(pen, length * 0.7, depth - 1)
    pen.left(45)
    pen.backward(length)


def save_svg(lines: list[tuple[float, float, float, float]], depth: int) -> Path:
    """Зберігає сформовані лінії у векторному SVG-зображенні."""
    coordinates = [coordinate for line in lines for coordinate in line]
    x_values = coordinates[::2]
    y_values = coordinates[1::2]
    margin = 20
    min_x, max_x = min(x_values) - margin, max(x_values) + margin
    min_y, max_y = min(y_values) - margin, max(y_values) + margin
    width, height = max_x - min_x, max_y - min_y

    svg_lines = "\n".join(
        f'<line x1="{x1}" y1="{-y1}" x2="{x2}" y2="{-y2}" />'
        for x1, y1, x2, y2 in lines
    )
    content = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{min_x} {-max_y} {width} {height}">
<title>Дерево Піфагора, рівень {depth}</title>
<rect x="{min_x}" y="{-max_y}" width="{width}" height="{height}" fill="white" />
<g stroke="forestgreen" stroke-width="1" fill="none">
{svg_lines}
</g>
</svg>
'''
    output_path = Path(__file__).with_name("task02.svg")
    output_path.write_text(content, encoding="utf-8")
    return output_path


def get_settings() -> tuple[int, str]:
    """Отримує рівень рекурсії та спосіб візуалізації."""
    parser = argparse.ArgumentParser(
        description="Малює фрактал «дерево Піфагора»."
    )
    parser.add_argument(
        "depth",
        nargs="?",
        type=int,
        help="рівень рекурсії, ціле число від 1",
    )
    parser.add_argument(
        "--renderer",
        choices=("svg", "turtle"),
        help="спосіб візуалізації: svg або turtle",
    )
    args = parser.parse_args()

    if args.depth is None:
        depth = read_depth()
        renderer = args.renderer or read_renderer()
        return depth, renderer
    if args.depth < 1:
        print("Аргумент рівня має бути не меншим за 1.")
        depth = read_depth()
    else:
        depth = args.depth
    return depth, args.renderer or "svg"


def show_turtle_tree(depth: int) -> None:
    """Відкриває вікно та малює фрактал черепашкою."""
    try:
        import turtle
    except ImportError:
        print("Для режиму turtle встановіть системний пакет python3-tk.")
        return

    try:
        screen = turtle.Screen()
    except Exception:
        print("Не вдалося відкрити графічне вікно для режиму turtle.")
        return
    screen.title("Дерево Піфагора")
    screen.setup(width=1000, height=800)

    pen = turtle.Turtle()
    pen.hideturtle()
    pen.speed(0)
    pen.color("forest green")
    pen.left(90)
    pen.penup()
    pen.goto(0, -350)
    pen.pendown()

    try:
        draw_tree_turtle(pen, 140, depth)
        screen.exitonclick()
    except Exception:
        print("Не вдалося завершити малювання у режимі turtle.")


def main() -> None:
    """Запускає побудову фрактала вибраним способом."""
    selected_depth, renderer = get_settings()
    depth = prepare_recursion_limit(selected_depth)

    if renderer == "turtle":
        show_turtle_tree(depth)
        return

    lines: list[tuple[float, float, float, float]] = []
    draw_tree(lines, 0, 0, 100, 90, depth)
    output_path = save_svg(lines, depth)
    print(f"Фрактал збережено у файлі: {output_path}")


if __name__ == "__main__":
    main()
