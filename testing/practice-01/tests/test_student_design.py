# -*- coding: utf-8 -*-
"""Тестовый набор КТ 1: от требования к тестовому случаю и первому дефекту.

Оракул (источник ожидаемых результатов):

* ``TASK_KT1.md`` — задание КТ 1, раздел «Правила по типам товаров»:
  по нему считается ожидаемое качество для каждого типа товара;
* ``GildedRoseRequirements_ru.md`` — текст требований ката (тот же, что
  лежит в учебном репозитории как ``requirements.md``);
* эталонная реализация того же ката в репозитории
  (``csharp.NUnit/GildedRoseTests/ApprovalTest.ThirtyDays.verified.txt``) —
  используется только там, где требование молчит о конкретной величине.

Принятые толкования (вопросы заказчику):

* П8 «зачарованные товары теряют качество в два раза быстрее обычных»
  трактуется так: до истечения срока ``-2`` в день вместо ``-1``,
  после истечения срока ``-4`` в день вместо ``-2``.
* П4 «качество Aged Brie увеличивается с возрастом»: ``+1`` в день, пока срок
  не истёк; в день истечения срока работают обе ветви правила, как в эталонной
  реализации, то есть ``+2``. Случай оставлен в таблице, но не автоматизирован,
  пока заказчик не подтвердит толкование.

Ожидаемые значения не берутся из текущего кода: расхождение с кодом —
это и есть предмет отчёта о дефекте.
"""

import pytest

from gilded_rose import GildedRose, Item

AGED_BRIE = "Aged Brie"
BACKSTAGE = "Backstage passes to a TAFKAL80ETC concert"
SULFURAS = "Sulfuras, Hand of Ragnaros"
CONJURED = "Conjured Mana Cake"
ORDINARY = "+5 Dexterity Vest"


def update_one_day(name, sell_in, quality):
    """Выполняет ровно одно обновление и возвращает пару (sell_in, quality).

    Состояние фиксируется после вызова ``update_quality()``: проверяются оба
    изменяемых поля, а не смесь состояния до и после обновления.
    """
    item = Item(name, sell_in, quality)
    GildedRose([item]).update_quality()
    return item.sell_in, item.quality


class TestOrdinaryItem:
    """П1-П3: обычный товар, границы срока и нижняя граница качества."""

    def test_t01_ordinary_before_expiry(self):
        # П1: срок не истёк, качество теряет 1 единицу за день.
        sell_in, quality = update_one_day(ORDINARY, 5, 10)
        assert sell_in == 4, f"срок должен уменьшиться на 1, получено {sell_in}"
        assert quality == 9, f"качество должно уменьшиться на 1, получено {quality}"

    def test_t02_ordinary_last_day_boundary(self):
        # П2 (граница 1/0): в последний день срок ещё не истёк, штрафа нет.
        sell_in, quality = update_one_day(ORDINARY, 1, 10)
        assert sell_in == 0, f"срок должен стать 0, получено {sell_in}"
        assert quality == 9, f"качество должно уменьшиться на 1, получено {quality}"

    def test_t03_ordinary_expired_boundary(self):
        # П2 (граница 0/-1): срок истёк, качество портится в два раза быстрее.
        sell_in, quality = update_one_day(ORDINARY, 0, 10)
        assert sell_in == -1, f"срок должен стать -1, получено {sell_in}"
        assert quality == 8, f"качество должно уменьшиться на 2, получено {quality}"

    def test_t04_quality_floor_before_expiry(self):
        # П3: качество не опускается ниже нуля.
        sell_in, quality = update_one_day(ORDINARY, 3, 0)
        assert sell_in == 2, f"срок должен уменьшиться на 1, получено {sell_in}"
        assert quality == 0, f"качество не должно стать отрицательным, получено {quality}"

    def test_t05_quality_floor_after_expiry(self):
        # П3 + П2: просрочка при quality = 1 не уводит качество в минус.
        sell_in, quality = update_one_day(ORDINARY, 0, 1)
        assert sell_in == -1, f"срок должен стать -1, получено {sell_in}"
        assert quality == 0, f"качество не должно стать отрицательным, получено {quality}"


class TestAgedBrie:
    """П4-П5: Aged Brie растёт по качеству и упирается в 50."""

    def test_t06_aged_brie_increases(self):
        # П4: качество увеличивается на 1 в день.
        sell_in, quality = update_one_day(AGED_BRIE, 5, 10)
        assert sell_in == 4, f"срок должен уменьшиться на 1, получено {sell_in}"
        assert quality == 11, f"качество должно увеличиться на 1, получено {quality}"

    def test_t07_aged_brie_quality_cap(self):
        # П5: качество никогда не превышает 50.
        sell_in, quality = update_one_day(AGED_BRIE, 5, 50)
        assert sell_in == 4, f"срок должен уменьшиться на 1, получено {sell_in}"
        assert quality == 50, f"качество не должно превышать 50, получено {quality}"


class TestBackstagePasses:
    """П6: ступени качества Backstage Passes и обнуление после концерта."""

    def test_t09_backstage_above_threshold(self):
        # П6 (граница 11/10): до концерта больше 10 дней — прибавка 1.
        sell_in, quality = update_one_day(BACKSTAGE, 11, 10)
        assert sell_in == 10, f"срок должен уменьшиться на 1, получено {sell_in}"
        assert quality == 11, f"качество должно увеличиться на 1, получено {quality}"

    def test_t10_backstage_threshold_ten(self):
        # П6 (граница 10/9): осталось 10 дней — прибавка 2.
        sell_in, quality = update_one_day(BACKSTAGE, 10, 10)
        assert sell_in == 9, f"срок должен уменьшиться на 1, получено {sell_in}"
        assert quality == 12, f"качество должно увеличиться на 2, получено {quality}"

    def test_t11_backstage_threshold_five(self):
        # П6 (граница 5/4): осталось 5 дней — прибавка 3.
        sell_in, quality = update_one_day(BACKSTAGE, 5, 10)
        assert sell_in == 4, f"срок должен уменьшиться на 1, получено {sell_in}"
        assert quality == 13, f"качество должно увеличиться на 3, получено {quality}"

    def test_t12_backstage_after_concert(self):
        # П6: после концерта качество падает до 0.
        sell_in, quality = update_one_day(BACKSTAGE, 0, 10)
        assert sell_in == -1, f"срок должен стать -1, получено {sell_in}"
        assert quality == 0, f"после концерта качество должно стать 0, получено {quality}"

    @pytest.mark.parametrize(
        "sell_in,expected_quality",
        [
            (11, 11),  # больше 10 дней: прибавка 1
            (10, 12),  # ровно 10 дней: прибавка 2
            (6, 12),   # ровно 6 дней: прибавка 2
            (5, 13),   # ровно 5 дней: прибавка 3
        ],
        ids=["sell_in=11", "sell_in=10", "sell_in=6", "sell_in=5"],
    )
    def test_t16_backstage_threshold_matrix(self, sell_in, expected_quality):
        """Усложнение: соседние значения обоих порогов в одном наборе.

        Порог 11/10 меняет прибавку с 1 на 2, порог 6/5 — с 2 на 3.
        Значения по обе стороны каждого порога показывают, что переход
        происходит ровно на указанном значении срока.
        """
        actual_sell_in, quality = update_one_day(BACKSTAGE, sell_in, 10)
        assert actual_sell_in == sell_in - 1, (
            f"срок должен уменьшиться на 1, получено {actual_sell_in}"
        )
        assert quality == expected_quality, (
            f"при sell_in={sell_in} ожидалось качество {expected_quality}, "
            f"получено {quality}"
        )


class TestSulfuras:
    """П7: Sulfuras не меняется никогда."""

    def test_t13_sulfuras_never_changes(self):
        sell_in, quality = update_one_day(SULFURAS, 0, 80)
        assert sell_in == 0, f"срок Sulfuras не должен меняться, получено {sell_in}"
        assert quality == 80, f"качество Sulfuras не должно меняться, получено {quality}"


class TestConjured:
    """П8: новая функциональность, которой в коде ещё нет."""

    def test_t14_conjured_loses_quality_twice_as_fast(self):
        # П8: зачарованный товар теряет качество вдвое быстрее обычного.
        sell_in, quality = update_one_day(CONJURED, 5, 10)
        assert sell_in == 4, f"срок должен уменьшиться на 1, получено {sell_in}"
        assert quality == 8, (
            "зачарованный товар должен терять 2 единицы качества за день "
            f"(10 - 2 = 8), получено {quality}"
        )
