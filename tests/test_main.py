"""Сквозные тесты утилиты командной строки."""
import pytest

from main import EXIT_CONFIG_ERROR, EXIT_IO_ERROR, EXIT_OK, main

ARGPARSE_ERROR = 2

CONFIG = """let width = 1.5
let height = .{* width 2.0}.
'окно'
[.{min width}.; .{+ width height}.; [.{min width height .5}.]]
"""

EXPECTED = """<?xml version="1.0" encoding="UTF-8"?>
<config>
  <string>окно</string>
  <array>
    <number>1.5</number>
    <number>4.50</number>
    <array>
      <number>0.5</number>
    </array>
  </array>
</config>
"""


def run(tmp_path, text):
    """Запускает утилиту на тексте text и возвращает код и путь вывода."""
    source = tmp_path / "in.conf"
    target = tmp_path / "out.xml"
    source.write_text(text, encoding="utf-8")
    code = main(["-i", str(source), "-o", str(target)])
    return code, target


def test_translate_file(tmp_path):
    """Корректная конфигурация переводится в XML."""
    code, target = run(tmp_path, CONFIG)
    assert code == EXIT_OK
    assert target.read_text(encoding="utf-8") == EXPECTED


def test_long_options(tmp_path):
    """Длинные ключи --input и --output."""
    source = tmp_path / "in.conf"
    target = tmp_path / "out.xml"
    source.write_text("'a'", encoding="utf-8")
    code = main(["--input", str(source), "--output", str(target)])
    assert code == EXIT_OK
    assert "<string>a</string>" in target.read_text(encoding="utf-8")


def test_file_with_bom(tmp_path):
    """Файл в UTF-8 с BOM читается без ошибок."""
    source = tmp_path / "in.conf"
    target = tmp_path / "out.xml"
    source.write_text("'a'", encoding="utf-8-sig")
    assert main(["-i", str(source), "-o", str(target)]) == EXIT_OK


def test_syntax_error(tmp_path, capsys):
    """Синтаксическая ошибка: код 1, сообщение, файл не создан."""
    code, target = run(tmp_path, "[1.5 2.5]")
    assert code == EXIT_CONFIG_ERROR
    assert "строка 1, столбец 6" in capsys.readouterr().err
    assert not target.exists()


def test_evaluation_error(tmp_path, capsys):
    """Ошибка вычисления: код 1 и сообщение."""
    code, _ = run(tmp_path, ".{+ a 1.0}.")
    assert code == EXIT_CONFIG_ERROR
    assert "константа 'a' не определена" in capsys.readouterr().err


def test_missing_input(tmp_path, capsys):
    """Входной файл не существует."""
    missing = tmp_path / "missing.conf"
    code = main(["-i", str(missing), "-o", str(tmp_path / "out.xml")])
    assert code == EXIT_IO_ERROR
    assert "Ошибка ввода-вывода" in capsys.readouterr().err


def test_missing_arguments():
    """Без обязательных ключей argparse завершает работу с кодом 2."""
    with pytest.raises(SystemExit) as info:
        main([])
    assert info.value.code == ARGPARSE_ERROR
