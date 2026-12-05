# -*- coding: utf-8 -*-
"""Собственные проверки КТ 3: исследуем «Медиаполку» и подтверждаем исправления.

Каждое ожидение рассчитано по требованиям R1–R6 до запуска.
Каждый тест начинается с независимого состояния: state = new_state().
Отказ проверяется сравнением состояния со снимком до операции.
"""

import unittest
from copy import deepcopy

from mediapolka import issue, new_state, return_loan


class StudentTests(unittest.TestCase):
    """Проверки требований R1–R6."""

    def test_t01_quantity_three_is_allowed(self):
        # R2: разрешены целые количества 1, 2 и 3 включительно.
        state = new_state()
        result = issue(state, "mic", "3")

        self.assertTrue(result["ok"])
        self.assertEqual(result["message"], "Выдано")
        self.assertEqual(state["stock"]["mic"], 0)
        self.assertEqual(state["loans"][0]["quantity"], 3)

    def test_t02_quantity_four_is_rejected(self):
        # R2: количество больше 3 отклоняется, состояние не меняется.
        state = new_state()
        before = deepcopy(state)
        result = issue(state, "mic", "4")

        self.assertFalse(result["ok"])
        self.assertEqual(result["message"], "Введите целое количество от 1 до 3")
        self.assertEqual(state, before)

    def test_t03_quantity_zero_is_rejected(self):
        # R2: нулевое количество отклоняется, состояние не меняется.
        state = new_state()
        before = deepcopy(state)
        result = issue(state, "mic", "0")

        self.assertFalse(result["ok"])
        self.assertEqual(result["message"], "Введите целое количество от 1 до 3")
        self.assertEqual(state, before)

    def test_t04_quantity_is_not_a_positive_integer_is_rejected(self):
        # R2: пустая строка, текст, дробь и отрицательное число отклоняются.
        for text in ("", "   ", "abc", "1.5", "-1"):
            with self.subTest(text=text):
                state = new_state()
                before = deepcopy(state)
                result = issue(state, "mic", text)

                self.assertFalse(result["ok"])
                self.assertEqual(result["message"], "Введите целое количество от 1 до 3")
                self.assertEqual(state, before)

    def test_t05_not_enough_equipment_is_rejected(self):
        # R3: запрошено больше, чем есть (штатив один, просят два).
        state = new_state()
        before = deepcopy(state)
        result = issue(state, "tripod", "2")

        self.assertFalse(result["ok"])
        self.assertEqual(result["message"], "Недостаточно оборудования")
        self.assertEqual(state, before)

    def test_t06_exactly_available_is_allowed(self):
        # R3, соседняя проверка: ровно столько, сколько есть, выдать можно.
        state = new_state()
        result = issue(state, "tripod", "1")

        self.assertTrue(result["ok"])
        self.assertEqual(state["stock"]["tripod"], 0)
        self.assertEqual(state["loans"][0]["quantity"], 1)

    def test_t07_rejected_issue_does_not_consume_id(self):
        # R4: отказ не расходует идентификатор, счётчик ID не сдвигается.
        state = new_state()
        issue(state, "mic", "9")
        result = issue(state, "mic", "1")

        self.assertTrue(result["ok"])
        self.assertEqual(result["loan_id"], 1)
        self.assertEqual(state["next_id"], 2)

    def test_t08_successful_issue_increments_id(self):
        # R4: идентификаторы начинаются с 1 и увеличиваются на 1.
        state = new_state()
        first = issue(state, "mic", "1")
        second = issue(state, "tripod", "1")

        self.assertEqual(first["loan_id"], 1)
        self.assertEqual(second["loan_id"], 2)
        self.assertEqual(len(state["loans"]), 2)
        self.assertEqual(state["loans"][1]["status"], "issued")

    def test_t09_return_restores_stock_and_keeps_history(self):
        # R5: возврат возвращает остаток, меняет статус и не создаёт новую запись.
        state = new_state()
        issued = issue(state, "mic", "2")
        returned = return_loan(state, issued["loan_id"])

        self.assertTrue(returned["ok"])
        self.assertEqual(returned["message"], "Возвращено")
        self.assertEqual(state["stock"]["mic"], 3)
        self.assertEqual(len(state["loans"]), 1)
        self.assertEqual(state["loans"][0]["status"], "returned")

    def test_t10_repeated_return_is_rejected(self):
        # R6: повторный возврат той же записи отклоняется, состояние не меняется.
        state = new_state()
        issued = issue(state, "mic", "2")
        return_loan(state, issued["loan_id"])
        before = deepcopy(state)
        again = return_loan(state, issued["loan_id"])

        self.assertFalse(again["ok"])
        self.assertEqual(again["message"], "Уже возвращено")
        self.assertEqual(state, before)

    def test_t11_unknown_id_is_rejected(self):
        # R6, соседняя проверка: неизвестный идентификатор отклоняется.
        state = new_state()
        before = deepcopy(state)
        result = return_loan(state, 999)

        self.assertFalse(result["ok"])
        self.assertEqual(result["message"], "Выдача не найдена")
        self.assertEqual(state, before)

    def test_t12_states_are_independent(self):
        # R1: независимые экземпляры состояния не влияют друг на друга.
        first = new_state()
        second = new_state()
        issue(first, "mic", "2")

        self.assertEqual(first["stock"]["mic"], 1)
        self.assertEqual(second["stock"]["mic"], 3)
        self.assertEqual(second["loans"], [])
