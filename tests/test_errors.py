"""Тесты сообщений о синтаксических ошибках."""
import pytest

from config_parser import ConfigSyntaxError, parse


def message(text):
    """Возвращает текст ошибки, которую даёт разбор text."""
    with pytest.raises(ConfigSyntaxError) as info:
        parse(text)
    return str(info.value)


def test_integer_is_not_number():
    """Целое число без точки не является числом."""
    assert "строка 1, столбец 1" in message("1")
    assert "неожиданный символ '1'" in message("1")


def test_uppercase_name():
    """Имя с заглавной буквой недопустимо."""
    assert "столбец 5" in message("let X = 1.5")


def test_bare_name_is_not_value():
    """Имя вне выражения не является значением."""
    assert "неожиданная лексема 'x'" in message("x")


def test_unclosed_array():
    """Незакрытый массив."""
    assert "неожиданный конец текста" in message("[1.5; 2.5")


def test_wrong_separator():
    """В массиве нет разделителя «;»."""
    text = message("[1.5 2.5]")
    assert "столбец 6" in text
    assert "неожиданная лексема '2.5'" in text


def test_trailing_separator():
    """Лишний разделитель перед закрывающей скобкой."""
    assert "неожиданная лексема ']'" in message("[1.5;]")


def test_unclosed_expr():
    """Незакрытое константное выражение."""
    assert "неожиданный конец текста" in message(".{+ a 1.0")


def test_expr_without_operands():
    """Выражение без операндов."""
    assert "неожиданная лексема '}.'" in message(".{min}.")


def test_expr_without_operation():
    """Выражение без операции."""
    assert "неожиданная лексема 'a'" in message(".{ a 1.0}.")


def test_let_without_equals():
    """Объявление без знака равенства."""
    assert "неожиданная лексема '1.5'" in message("let a 1.5")


def test_let_without_name():
    """Объявление без имени."""
    assert "неожиданная лексема '='" in message("let = .5")


def test_unclosed_string():
    """Строка без закрывающей кавычки."""
    assert "неожиданный символ" in message("'abc")


def test_error_on_third_line():
    """Позиция ошибки считается с учётом переводов строк."""
    assert "строка 3, столбец 3" in message("\n\n  @")
