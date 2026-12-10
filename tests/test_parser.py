"""Тесты разбора корректных конфигураций."""
from config_parser import parse


def test_empty_text():
    """Пустой текст даёт пустое дерево."""
    assert parse("").children == []


def test_number():
    """Число с точкой, с целой частью и без неё."""
    for text in ("3.14", ".5"):
        node = parse(text).children[0]
        assert node.data == "number"
        assert node.children[0] == text


def test_string():
    """Строка в одинарных кавычках."""
    node = parse("'Это строка'").children[0]
    assert node.data == "string"
    assert node.children[0] == "'Это строка'"


def test_array():
    """Массив с разделителем «;»."""
    node = parse("[1.5; 2.5; 'a']").children[0]
    assert node.data == "array"
    assert len(node.children) == 3


def test_empty_array():
    """Пустой массив."""
    node = parse("[]").children[0]
    assert node.data == "array"
    assert node.children == []


def test_nested_array():
    """Вложенные массивы."""
    outer = parse("[[.1; .2]; 'a']").children[0]
    assert outer.children[0].data == "array"
    assert len(outer.children[0].children) == 2


def test_let():
    """Объявление константы."""
    node = parse("let my_name = 1.5").children[0]
    assert node.data == "let"
    assert node.children[0] == "my_name"
    assert node.children[1].data == "number"


def test_expr():
    """Константное выражение в префиксной форме."""
    node = parse(".{+ x 1.0}.").children[0]
    assert node.data == "expr"
    assert node.children[0] == "+"
    assert node.children[1].data == "name"
    assert node.children[2].data == "number"


def test_nested_expr():
    """Вложенное выражение."""
    node = parse(".{* .{+ a 1.0}. 2.0}.").children[0]
    assert node.children[0] == "*"
    assert node.children[1].data == "expr"


def test_min_many_args():
    """min принимает несколько аргументов."""
    node = parse(".{min a b 3.0}.").children[0]
    assert node.children[0] == "min"
    assert len(node.children) == 4


def test_expr_in_array_and_let():
    """Выражение внутри массива и в объявлении."""
    tree = parse("let b = .{- a .5}.\n[.{min a b}.; 'x']")
    assert [c.data for c in tree.children] == ["let", "array"]


def test_several_statements():
    """Несколько конструкций подряд."""
    tree = parse("let a = 1.5\nlet b = .{+ a a}.\n'x'")
    assert len(tree.children) == 3