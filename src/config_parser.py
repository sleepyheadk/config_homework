"""Разбор текста учебного конфигурационного языка."""
from lark import Lark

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


def parse(text):
    """Возвращает дерево разбора текста конфигурации."""
    return _PARSER.parse(text)