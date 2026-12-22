"""Check that the figures in an answer come from its sources."""

import re

_NUMBER = re.compile(r"\d+(?:[  .,]\d{3})*(?:[.,]\d+)?")
_MILLIONS = re.compile(r"\s*(?:million|millones|millón)", re.IGNORECASE)
_WORDS = {
    "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
    "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10",
    "un": "1", "uno": "1", "una": "1", "dos": "2", "tres": "3", "cuatro": "4",
    "cinco": "5", "seis": "6", "siete": "7", "ocho": "8", "nueve": "9", "diez": "10",
}  # fmt: skip


def unsupported_numbers(answer: str, *sources: str) -> set[str]:
    """Return the figures written in `answer` that appear in none of the sources.

    "35 000 000", "35,000,000" and "35 million" count as the same figure, and a
    source may spell a small number as a word.
    """
    known = _figures(" ".join(sources))
    words = re.findall(r"[a-z]+", " ".join(sources).lower())
    known |= {_WORDS[word] for word in words if word in _WORDS}
    return _figures(answer) - known


def _figures(text: str) -> set[str]:
    figures = set()
    for found in _NUMBER.finditer(text):
        match = found.group()
        whole = re.sub(r"[  .,](?=\d{3}(?:\D|$))", "", match)
        figure = whole.replace(",", ".")
        if _MILLIONS.match(text, found.end()):
            figure = f"{float(figure) * 1_000_000:.0f}"
        figures.add(figure)
    return figures
