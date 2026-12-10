"""Разбор текста учебного конфигурационного языка."""
from lark import Lark
from lark.exceptions import UnexpectedCharacters, UnexpectedInput

GRAMMAR = r"""
start: statement*

?statement: let | value

let: "let" NAME "=" value

?value: number | string | array | expr

number: NUMBER
string: STRING
array: "[" (value (";" value)*)? "]"
expr: ".{" OP operand+ "}."

?operand: value | name
name: NAME

OP: "+" | "-" | "*" | "min"
NUMBER: /\d*\.\d+/
STRING: /'[^']*'/
NAME: /[_a-z]+/

%import common.WS
%ignore WS
"""

_PARSER = Lark(GRAMMAR, parser="lalr")


class ConfigSyntaxError(Exception):
    """Синтаксическая ошибка во входном тексте."""


def _describe(error):
    """Возвращает словесное описание причины ошибки разбора."""
    if isinstance(error, UnexpectedCharacters):
        return f"неожиданный символ {error.char!r}"
    if error.token:
        return f"неожиданная лексема {str(error.token)!r}"
    return "неожиданный конец текста"


def parse(text):
    """Возвращает дерево разбора текста конфигурации.

    При синтаксической ошибке выбрасывает ConfigSyntaxError
    с указанием строки и столбца.
    """
    try:
        return _PARSER.parse(text)
    except UnexpectedInput as error:
        raise ConfigSyntaxError(
            f"Синтаксическая ошибка (строка {error.line}, "
            f"столбец {error.column}): {_describe(error)}"
        ) from error
