"""Проверка, что все примеры из папки examples переводятся без ошибок."""
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from main import EXIT_OK, main

MIN_EXAMPLES = 3
EXAMPLES = sorted((Path(__file__).parent.parent / "examples").glob("*.conf"))


def test_examples_exist():
    """В папке examples есть хотя бы три примера."""
    assert len(EXAMPLES) >= MIN_EXAMPLES


@pytest.mark.parametrize("source", EXAMPLES, ids=lambda path: path.stem)
def test_example_translates(source, tmp_path):
    """Пример переводится в корректный XML с корнем <config>."""
    target = tmp_path / "out.xml"
    assert main(["-i", str(source), "-o", str(target)]) == EXIT_OK
    root = ET.fromstring(target.read_bytes())
    assert root.tag == "config"
    assert len(root) > 0
