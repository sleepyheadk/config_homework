"""Проверка, что каркас проекта работает."""
from main import main


def test_main_runs(capsys):
    """main() выполняется и печатает название утилиты."""
    main()
    assert capsys.readouterr().out.strip() == "config-translator"