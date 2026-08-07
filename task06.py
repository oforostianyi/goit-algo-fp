"""Порівняння жадібного алгоритму та динамічного програмування для вибору їжі."""

items = {
    "pizza": {"cost": 50, "calories": 300},
    "hamburger": {"cost": 40, "calories": 250},
    "hot-dog": {"cost": 30, "calories": 200},
    "pepsi": {"cost": 10, "calories": 100},
    "cola": {"cost": 15, "calories": 220},
    "potato": {"cost": 25, "calories": 350},
}


def validate_budget(budget: int) -> None:
    """Перевіряє коректність обмеження бюджету."""
    if not isinstance(budget, int) or budget < 0:
        raise ValueError("Бюджет має бути невід'ємним цілим числом.")


def greedy_algorithm(items: dict[str, dict[str, int]], budget: int) -> tuple[int, int, list[str]]:
    """
    Обирає страви за спаданням співвідношення калорій до вартості (жадібний алгоритм).
    Цей підхід швидкий, але не гарантує абсолютно найкращий результат.
    """
    # Перевірка валідності бюджету
    validate_budget(budget)

    total_calories = 0
    remaining_budget = budget
    chosen_items = []

    # Сортуємо товари за "ефективністю": калорії на одну одиницю вартості
    # Використовуємо reverse=True, щоб спочатку йшли найбільш вигідні страви
    sorted_items = sorted(
        items.items(),
        key=lambda item: item[1]["calories"] / item[1]["cost"],
        reverse=True,
    )

    # Перебираємо відсортовані товари
    for name, details in sorted_items:
        # Якщо ціна поточної страви менша або дорівнює залишковому бюджету
        if details["cost"] <= remaining_budget:
            # Додаємо страву до списку обраних
            chosen_items.append(name)
            # Оновлюємо загальну кількість калорій
            total_calories += details["calories"]
            # Віднімаємо ціну від залишкового бюджету
            remaining_budget -= details["cost"]

    # Повертаємо загальні калорії, загальну витрачену суму та список страв
    return total_calories, budget - remaining_budget, chosen_items


def dynamic_programming(items: dict[str, dict[str, int]], budget: int) -> tuple[int, int, list[str]]:
    """
    Знаходить оптимальний набір страв методом динамічного програмування (задача про рюкзак).
    Цей метод гарантує знаходження максимально можливої кількості калорій.
    """
    validate_budget(budget)
    item_names = list(items)

    # Створюємо двовимірну таблицю (dp_table), де:
    # dp_table[i][j] — це максимальна кількість калорій, яку можна отримати
    # використовуючи перші i страв при бюджеті j.
    dp_table = [[0] * (budget + 1) for _ in range(len(item_names) + 1)]

    # Заповнюємо таблицю
    for row, name in enumerate(item_names, start=1):
        cost = items[name]["cost"]
        calories = items[name]["calories"]
        for current_budget in range(budget + 1):
            # Варіант 1: Ми НЕ беремо поточну страву
            # Значення копіюється з попереднього рядка (попередня кількість калорій для цього бюджету)
            dp_table[row][current_budget] = dp_table[row - 1][current_budget]

            # Варіант 2: Ми ПРИЙМАЄМО поточну страву (якщо вона влізає в бюджет)
            if cost <= current_budget:
                # Рахуємо калорії, якщо ми додаємо цю страву до найкращого результату
                # для залишкового бюджету (current_budget - cost)
                with_item = dp_table[row - 1][current_budget - cost] + calories

                # Обираємо максимум між "не брати" та "взяти"
                dp_table[row][current_budget] = max(
                    dp_table[row][current_budget], with_item
                )

    # Відстеження обраних страв (Backtracking)
    chosen_items = []
    temp_budget = budget
    # Йдемо з кінця таблиці назад до початку, щоб побачити, які саме товари були додані
    for row in range(len(item_names), 0, -1):
        # Якщо значення в поточній комірці відрізняється від значення в комірці над нею,
        # це означає, що ми додали страву з цього рядка.
        if dp_table[row][temp_budget] != dp_table[row - 1][temp_budget]:
            name = item_names[row - 1]
            chosen_items.append(name)
            # Віднімаємо вартість цієї страви від тимчасового бюджету
            temp_budget -= items[name]["cost"]

    # Оскільки ми йшли з кінця, список вийде в зворотному порядку — повертаємо його
    chosen_items.reverse()

    # Розраховуємо загальну вартість обраних страв
    total_cost = sum(items[name]["cost"] for name in chosen_items)

    # Повертаємо максимальні калорії (знаходяться в останній комірці таблиці),
    # загальну вартість та список страв
    return dp_table[len(item_names)][budget], total_cost, chosen_items


def print_result(name: str, result: tuple[int, int, list[str]]) -> None:
    """Виводить результат роботи алгоритму у зрозумілому форматі."""
    total_calories, total_cost, chosen_items = result
    print(f"{name}:")
    print(f"  Обрані страви: {', '.join(chosen_items) or 'немає'}")
    print(f"  Витрачено: {total_cost}")
    print(f"  Калорійність: {total_calories}")


if __name__ == "__main__":
    budget = 100
    print(f"Бюджет: {budget}\n")
    print_result("Жадібний алгоритм", greedy_algorithm(items, budget))
    print_result("Динамічне програмування", dynamic_programming(items, budget))
