"""Тесты вычисления констант."""
from decimal import Decimal

import pytest

from config_parser import parse
from evaluator import ConfigError, evaluate


def run(text):
    """Разбирает и вычисляет текст конфигурации."""
    return evaluate(parse(text))


def error_text(text):
    """Возвращает сообщение ошибки вычисления для text."""
    with pytest.raises(ConfigError) as info:
        run(text)
    return str(info.value)


def test_number():
    """Числовой литерал."""
    assert run(".5") == [Decimal("0.5")]


def test_string():
    """Строка возвращается без кавычек."""
    assert run("'abc'") == ["abc"]


def test_nested_array():
    """Вложенный массив."""
    assert run("[1.5; 'a'; [.5]]") == [[Decimal("1.5"), "a", [Decimal("0.5")]]]


def test_let_is_not_in_result():
    """Объявление константы не попадает в результат."""
    assert run("let a = 1.5") == []


def test_add_with_constant():
    """Сложение константы и числа."""
    assert run("let a = 1.5\n.{+ a .5}.") == [Decimal("2.0")]


def test_subtract():
    """Вычитание."""
    assert run(".{- 3.5 1.0}.") == [Decimal("2.5")]


def test_multiply():
    """Умножение."""
    assert run(".{* 1.5 2.0}.") == [Decimal("3.0")]


def test_exact_arithmetic():
    """Десятичная арифметика без ошибок округления."""
    assert run(".{+ .1 .2}.") == [Decimal("0.3")]


def test_min():
    """min с несколькими аргументами."""
    assert run(".{min 3.0 1.5 2.0}.") == [Decimal("1.5")]


def test_min_single_argument():
    """min с одним аргументом."""
    assert run(".{min 2.5}.") == [Decimal("2.5")]


def test_nested_expr():
    """Вложенные выражения."""
    assert run(".{* .{+ 1.0 2.0}. .{- 5.0 1.0}.}.") == [Decimal("12")]


def test_constant_from_expr():
    """Константа, значение которой вычислено выражением."""
    text = "let a = .{+ 1.0 2.0}.\nlet b = .{* a a}.\n"
    text += "[.{min a b}.; .{+ b .5}.]"
    assert run(text) == [[Decimal("3.0"), Decimal("9.5")]]


def test_expr_in_array():
    """Выражения внутри массива."""
    text = "let a = 2.5\n[.{+ a a}.; .{min a 1.0}.]"
    assert run(text) == [[Decimal("5.0"), Decimal("1.0")]]


def test_undefined_constant():
    """Использование необъявленной константы."""
    text = error_text(".{+ a 1.0}.")
    assert "константа 'a' не определена" in text
    assert "строка 1, столбец 5" in text


def test_use_before_declaration():
    """Константа используется раньше объявления."""
    assert "не определена" in error_text(".{+ a 1.0}.\nlet a = .5")


def test_self_reference():
    """Константа не может ссылаться на саму себя."""
    assert "не определена" in error_text("let a = .{+ a 1.0}.")


def test_redeclaration():
    """Повторное объявление константы."""
    text = error_text("let a = .5\nlet a = 1.5")
    assert "уже объявлена" in text
    assert "строка 2, столбец 5" in text


def test_string_operand():
    """Строка в арифметике."""
    text = error_text(".{+ 'a' 1.0}.")
    assert "применима только к числам" in text
    assert "столбец 3" in text


def test_array_operand():
    """Массив в арифметике."""
    assert "только к числам" in error_text(".{min [.5] 1.0}.")


def test_string_constant_operand():
    """Строковая константа в арифметике."""
    assert "только к числам" in error_text("let s = 'x'\n.{+ s 1.0}.")


def test_too_many_operands():
    """Лишний операнд у бинарной операции."""
    assert "требует двух операндов" in error_text(".{+ 1.0 2.0 3.0}.")


def test_too_few_operands():
    """Недостаточно операндов у бинарной операции."""
    assert "требует двух операндов" in error_text(".{- 1.0}.")
