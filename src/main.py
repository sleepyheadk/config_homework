"""Точка входа: перевод учебного конфигурационного языка в XML."""
import argparse
import sys

from config_parser import ConfigSyntaxError, parse
from evaluator import ConfigError, evaluate
from xml_writer import to_xml

EXIT_OK = 0
EXIT_CONFIG_ERROR = 1
EXIT_IO_ERROR = 3


def parse_args(argv):
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        description="Перевод учебного конфигурационного языка в XML."
    )
    parser.add_argument("-i", "--input", required=True,
                        help="путь к входному файлу")
    parser.add_argument("-o", "--output", required=True,
                        help="путь к выходному XML-файлу")
    return parser.parse_args(argv)


def translate(text):
    """Переводит текст конфигурации в XML."""
    return to_xml(evaluate(parse(text)))


def main(argv=None):
    """Запускает утилиту и возвращает код завершения."""
    args = parse_args(argv)
    try:
        with open(args.input, encoding="utf-8-sig") as file:
            result = translate(file.read())
        with open(args.output, "w", encoding="utf-8") as file:
            file.write(result)
    except (ConfigSyntaxError, ConfigError) as error:
        print(error, file=sys.stderr)
        return EXIT_CONFIG_ERROR
    except OSError as error:
        print(f"Ошибка ввода-вывода: {error}", file=sys.stderr)
        return EXIT_IO_ERROR
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
