"""Моделювання кидків двох кубиків методом Монте-Карло."""

from __future__ import annotations

import argparse
import random
from collections import Counter
from pathlib import Path


def simulate_dice_rolls(num_rolls: int) -> dict[int, float]:
    """Повертає експериментальні ймовірності сум двох кубиків."""
    if not isinstance(num_rolls, int) or num_rolls <= 0:
        raise ValueError("Кількість кидків має бути додатним цілим числом.")

    counts = Counter(
        random.randint(1, 6) + random.randint(1, 6)
        for _ in range(num_rolls)
    )
    return {total: counts[total] / num_rolls for total in range(2, 13)}


def get_analytical_probabilities() -> dict[int, float]:
    """Повертає точні ймовірності сум для двох чесних кубиків."""
    return {
        total: min(total - 1, 13 - total) / 36
        for total in range(2, 13)
    }


def print_comparison(simulated: dict[int, float], analytical: dict[int, float]) -> None:
    """Виводить порівняльну таблицю експериментальних і точних результатів."""
    print("Сума | Монте-Карло | Аналітично | Відхилення")
    print("-----|-------------|------------|-----------")
    for total in range(2, 13):
        difference = simulated[total] - analytical[total]
        print(
            f"{total:>4} | {simulated[total]:>10.2%} | "
            f"{analytical[total]:>9.2%} | {difference:>+9.2%}"
        )


def save_svg(probabilities: dict[int, float]) -> Path:
    """Зберігає стовпчиковий графік у SVG без зовнішніх бібліотек."""
    width, height = 900, 550
    left, bottom, chart_width, chart_height = 75, 450, 760, 350
    maximum = 0.2
    bar_width = 48
    gap = 20
    bars = []

    for index, total in enumerate(range(2, 13)):
        probability = probabilities[total]
        bar_height = probability / maximum * chart_height
        x = left + index * (bar_width + gap)
        y = bottom - bar_height
        bars.append(
            f'<rect x="{x}" y="{y}" width="{bar_width}" height="{bar_height}" fill="#C13C4A" />'
            f'<text x="{x + bar_width / 2}" y="{bottom + 22}">{total}</text>'
            f'<text x="{x + bar_width / 2}" y="{y - 8}">{probability:.2%}</text>'
        )

    content = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">
<rect width="100%" height="100%" fill="white" />
<text x="450" y="35" class="title">Ймовірності сум двох кубиків: Монте-Карло</text>
<line x1="{left}" y1="{bottom}" x2="{left + chart_width}" y2="{bottom}" class="axis" />
<line x1="{left}" y1="{bottom}" x2="{left}" y2="{bottom - chart_height}" class="axis" />
<text x="450" y="505" class="axis-label">Сума чисел на кубиках</text>
<text x="22" y="280" class="axis-label" transform="rotate(-90 22 280)">Ймовірність</text>
{''.join(bars)}
<style>text {{ fill: #111; text-anchor: middle; font: 13px sans-serif; }} .title {{ font-size: 20px; font-weight: bold; }} .axis-label {{ font-size: 16px; }} .axis {{ stroke: #333; stroke-width: 2; }}</style>
</svg>'''
    output_path = Path(__file__).with_name("task07.svg")
    output_path.write_text(content, encoding="utf-8")
    return output_path


def plot_probabilities(probabilities: dict[int, float]) -> None:
    """Будує стовпчиковий графік експериментальних ймовірностей."""
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        output_path = save_svg(probabilities)
        print(f"Графік збережено у файлі: {output_path}")
        return

    totals = list(probabilities)
    values = list(probabilities.values())
    plt.bar(totals, values, color="#C13C4A")
    plt.xlabel("Сума чисел на кубиках")
    plt.ylabel("Ймовірність")
    plt.title("Ймовірність суми чисел на двох кубиках")
    plt.xticks(totals)
    plt.ylim(0, max(values) * 1.2)

    for total, probability in probabilities.items():
        plt.text(total, probability, f"{probability:.2%}", ha="center", va="bottom")

    plt.show()


def main() -> None:
    """Запускає симуляцію, порівняння й візуалізацію результатів."""
    parser = argparse.ArgumentParser(
        description="Моделює кидки двох кубиків методом Монте-Карло."
    )
    parser.add_argument(
        "--rolls",
        type=int,
        default=100_000,
        help="кількість кидків, за замовчуванням 100000",
    )
    parser.add_argument(
        "--seed",
        type=int,
        help="початкове значення генератора випадкових чисел",
    )
    args = parser.parse_args()

    if args.seed is not None:
        random.seed(args.seed)

    simulated = simulate_dice_rolls(args.rolls)
    analytical = get_analytical_probabilities()
    print(f"Кількість кидків: {args.rolls}")
    print_comparison(simulated, analytical)
    plot_probabilities(simulated)


if __name__ == "__main__":
    main()
