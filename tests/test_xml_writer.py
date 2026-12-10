"""Тесты генерации XML."""
from decimal import Decimal

from xml_writer import to_xml

HEADER = '<?xml version="1.0" encoding="UTF-8"?>\n'


def test_empty_config():
    """Пустая конфигурация даёт пустой корень."""
    assert to_xml([]) == HEADER + "<config />\n"


def test_number_and_string():
    """Число и строка на верхнем уровне."""
    expected = (
        HEADER
        + "<config>\n"
        + "  <number>1.5</number>\n"
        + "  <string>Привет</string>\n"
        + "</config>\n"
    )
    assert to_xml([Decimal("1.5"), "Привет"]) == expected


def test_nested_array():
    """Вложенный массив с отступами."""
    expected = (
        HEADER
        + "<config>\n"
        + "  <array>\n"
        + "    <number>0.5</number>\n"
        + "    <array>\n"
        + "      <string>a</string>\n"
        + "    </array>\n"
        + "  </array>\n"
        + "</config>\n"
    )
    assert to_xml([[Decimal(".5"), ["a"]]]) == expected


def test_empty_array_and_string():
    """Пустой массив и пустая строка."""
    text = to_xml([[], ""])
    assert "<array />" in text
    assert "<string />" in text


def test_special_characters_escaped():
    """Спецсимволы XML экранируются."""
    assert "<string>a &lt; b &amp; c</string>" in to_xml(["a < b & c"])


def test_no_exponent_in_numbers():
    """Числа выводятся без экспоненциальной записи."""
    assert "<number>0.0000001</number>" in to_xml([Decimal(".0000001")])
