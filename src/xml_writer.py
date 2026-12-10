"""Генерация XML из вычисленных значений конфигурации."""
import xml.etree.ElementTree as ET
from decimal import Decimal

XML_HEADER = '<?xml version="1.0" encoding="UTF-8"?>\n'


def add_value(parent, value):
    """Добавляет к parent элемент, представляющий value."""
    if isinstance(value, Decimal):
        ET.SubElement(parent, "number").text = format(value, "f")
    elif isinstance(value, str):
        ET.SubElement(parent, "string").text = value
    else:
        array = ET.SubElement(parent, "array")
        for item in value:
            add_value(array, item)


def to_xml(values):
    """Возвращает XML-документ с корнем <config> для списка значений."""
    root = ET.Element("config")
    for value in values:
        add_value(root, value)
    ET.indent(root)
    return XML_HEADER + ET.tostring(root, encoding="unicode") + "\n"
