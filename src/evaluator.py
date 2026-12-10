"""Вычисление констант на этапе трансляции."""
import operator
from decimal import Decimal


BINARY_ARITY = 2
OPERATIONS = {"+": operator.add, "-": operator.sub, "*": operator.mul}
MIN_OPERATION = "min"
LET_STATEMENT = "let"


class ConfigError(Exception):
    """Семантическая ошибка в конфигурации."""


def make_error(token, text):
    """Создаёт ошибку с позицией токена в исходном тексте."""
    return ConfigError(
        f"Ошибка (строка {token.line}, столбец {token.column}): {text}"
    )


def number_value(node, _env):
    """Значение числового литерала."""
    return Decimal(node.children[0])


def string_value(node, _env):
    """Значение строкового литерала без кавычек."""
    return node.children[0][1:-1]


def array_value(node, env):
    """Значение массива: список вычисленных элементов."""
    return [value_of(child, env) for child in node.children]


def name_value(node, env):
    """Значение ранее объявленной константы."""
    token = node.children[0]
    if str(token) not in env:
        raise make_error(token, f"константа '{token}' не определена")
    return env[str(token)]


def expr_value(node, env):
    """Значение константного выражения в префиксной форме."""
    op, *operands = node.children
    args = [value_of(child, env) for child in operands]
    if not all(isinstance(arg, Decimal) for arg in args):
        raise make_error(op, f"операция '{op}' применима только к числам")
    if op == MIN_OPERATION:
        return min(args)
    if len(args) != BINARY_ARITY:
        raise make_error(op, f"операция '{op}' требует двух операндов")
    return OPERATIONS[str(op)](*args)


HANDLERS = {
    "number": number_value,
    "string": string_value,
    "array": array_value,
    "name": name_value,
    "expr": expr_value,
}


def value_of(node, env):
    """Вычисляет значение узла дерева по его типу."""
    return HANDLERS[str(node.data)](node, env)


def declare(node, env):
    """Обрабатывает объявление константы let."""
    name, value_node = node.children
    if str(name) in env:
        raise make_error(name, f"константа '{name}' уже объявлена")
    env[str(name)] = value_of(value_node, env)


def evaluate(tree):
    """Вычисляет константы и возвращает значения конфигурации.

    Объявления let в результат не попадают.
    """
    env = {}
    result = []
    for node in tree.children:
        if node.data == LET_STATEMENT:
            declare(node, env)
        else:
            result.append(value_of(node, env))
    return result
