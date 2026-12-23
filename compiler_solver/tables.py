"""A table as plain data, so the CLI and the GUI can both draw it."""
from dataclasses import dataclass


@dataclass
class Table:
    title: str
    header: list
    rows: list