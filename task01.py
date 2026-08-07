"""Операції з однозв'язним списком: реверсування, сортування та злиття."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional


@dataclass
class Node:
    """Вузол однозв'язного списку."""

    data: int
    next: Optional["Node"] = None


class LinkedList:
    """Однозв'язний список цілих чисел."""

    def __init__(self, values: Iterable[int] = ()) -> None:
        self.head: Optional[Node] = None
        for value in values:
            self.append(value)

    def append(self, data: int) -> None:
        """Додає новий елемент у кінець списку."""
        new_node = Node(data)
        if self.head is None:
            self.head = new_node
            return

        current = self.head
        while current.next is not None:
            current = current.next
        current.next = new_node

    def reverse(self) -> None:
        """Реверсує список, змінюючи посилання між його вузлами."""
        previous: Optional[Node] = None
        current = self.head

        while current is not None:
            next_node = current.next
            current.next = previous
            previous = current
            current = next_node

        self.head = previous

    def sort(self) -> None:
        """Сортує список методом злиття."""
        self.head = self._merge_sort(self.head)

    @staticmethod
    def merge_sorted(first: "LinkedList", second: "LinkedList") -> "LinkedList":
        """Повертає новий список, утворений злиттям двох відсортованих списків.

        Вузли початкових списків перевикористовуються, тому після виклику їх не
        слід використовувати як окремі списки.
        """
        merged = LinkedList()
        merged.head = LinkedList._merge(first.head, second.head)
        first.head = None
        second.head = None
        return merged

    @staticmethod
    def _merge_sort(head: Optional[Node]) -> Optional[Node]:
        """Рекурсивно сортує ланцюжок вузлів методом злиття."""
        if head is None or head.next is None:
            return head

        middle = LinkedList._find_middle(head)
        right_head = middle.next
        middle.next = None

        left_sorted = LinkedList._merge_sort(head)
        right_sorted = LinkedList._merge_sort(right_head)
        return LinkedList._merge(left_sorted, right_sorted)

    @staticmethod
    def _find_middle(head: Node) -> Node:
        """Знаходить останній вузол лівої половини списку."""
        slow = head
        fast = head.next

        while fast is not None and fast.next is not None:
            if slow.next is None:
                break
            slow = slow.next
            fast = fast.next.next

        return slow

    @staticmethod
    def _merge(first: Optional[Node], second: Optional[Node]) -> Optional[Node]:
        """Зливає два відсортовані ланцюжки вузлів."""
        dummy = Node(0)
        tail = dummy

        while first is not None and second is not None:
            if first.data <= second.data:
                tail.next = first
                first = first.next
            else:
                tail.next = second
                second = second.next
            tail = tail.next

        tail.next = first if first is not None else second
        return dummy.next

    def to_list(self) -> list[int]:
        """Повертає значення вузлів у вигляді звичайного списку."""
        values = []
        current = self.head
        while current is not None:
            values.append(current.data)
            current = current.next
        return values

    def __str__(self) -> str:
        """Формує зручне текстове подання списку."""
        return " -> ".join(map(str, self.to_list())) or "Порожній список"


if __name__ == "__main__":
    linked_list = LinkedList([3, 1, 4, 1, 5, 9, 2])
    print(f"Початковий список: {linked_list}")

    linked_list.reverse()
    print(f"Реверсований список: {linked_list}")

    linked_list.sort()
    print(f"Відсортований список: {linked_list}")

    first_list = LinkedList([1, 3, 5, 7])
    second_list = LinkedList([2, 4, 6, 8])
    merged_list = LinkedList.merge_sorted(first_list, second_list)
    print(f"Об'єднаний відсортований список: {merged_list}")
