"""shamy-tashkeel: the Arabic vowel marks, named, counted and removed.

Arabic is written either bare (``محمد``) or with the short vowels marked (``مُحَمَّد``). The
marks carry information, and they also break exact matching, sorting and a naive diff, so most
processing starts by removing them and keeping a count so the decision stays visible.

    >>> from shamy_tashkeel import strip_marks, vowelisation
    >>> strip_marks("\u0645\u064f\u062d\u064e\u0645\u064e\u0651\u062f")
    'محمد'
    >>> vowelisation("\u0645\u064f\u062d\u064e\u0645\u064e\u0651\u062f")
    0.75
"""

from __future__ import annotations

from ._marks import (
    ALL_MARKS,
    DAGGER_ALEF,
    QURANIC,
    TATWEEL,
    VOWELS,
    canonical,
    count_marks,
    dagger_alef_to_alef,
    describe,
    has_marks,
    is_vowelised,
    shadda_first,
    strip_marks,
    vowelisation,
)

__version__ = "0.1.0"

__all__ = [
    "strip_marks",
    "count_marks",
    "vowelisation",
    "is_vowelised",
    "has_marks",
    "describe",
    "canonical",
    "shadda_first",
    "dagger_alef_to_alef",
    "VOWELS",
    "QURANIC",
    "ALL_MARKS",
    "TATWEEL",
    "DAGGER_ALEF",
]
