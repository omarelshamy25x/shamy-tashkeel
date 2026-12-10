"""The marks that sit on Arabic letters: what they are, and how to take them off.

Arabic can be written with the short vowels marked (``مُحَمَّد``) or bare (``محمد``). The marks
carry information, but they also break exact matching, sort order and a naive diff, so most
processing starts by removing them and keeping a count so the decision is visible.

This module names the marks, removes them, counts them, and puts them in canonical order.
"""

from __future__ import annotations

import numbers
import unicodedata

#: The eight marks every Arabic reader knows, by the name used in the grammar books.
VOWELS = {
    "\u064e": "fatha",
    "\u064f": "damma",
    "\u0650": "kasra",
    "\u0652": "sukun",
    "\u0651": "shadda",
    "\u064b": "fathatan",
    "\u064d": "kasratan",
    "\u064c": "dammatan",
}

#: Short vowels and tanween used to measure vowel coverage, without sukun or shadda.
_SHORT_VOWELS = frozenset("\u064b\u064c\u064d\u064e\u064f\u0650")

#: The superscript alef, which is a vowel mark but stands for a letter.
DAGGER_ALEF = "\u0670"

#: The tatweel, a stretching character with no sound at all.
TATWEEL = "\u0640"

#: The marks used in Quranic text: the small high letters, the waqf signs and the like.
QURANIC = (
    "\u0610\u0611\u0612\u0613\u0614\u0615\u0616\u0617\u0618\u0619\u061a"
    "\u0653\u0654\u0655\u0656\u0657\u0658\u0659\u065a\u065b\u065c\u065d\u065e\u065f"
    "\u06d6\u06d7\u06d8\u06d9\u06da\u06db\u06dc\u06dd\u06de\u06df\u06e0\u06e1\u06e2"
    "\u06e3\u06e4\u06e5\u06e6\u06e7\u06e8\u06e9\u06ea\u06eb\u06ec\u06ed"
    "\u08d3\u08d4\u08d5\u08d6\u08d7\u08d8\u08d9\u08da\u08db\u08dc\u08dd\u08de\u08df"
    "\u08e0\u08e1\u08e2\u08e3\u08e4\u08e5\u08e6\u08e7\u08e8\u08e9\u08ea\u08eb\u08ec"
    "\u08ed\u08ee\u08ef\u08f0\u08f1\u08f2"
)

#: Every mark this module knows how to name.
ALL_MARKS = dict(VOWELS)
ALL_MARKS[DAGGER_ALEF] = "dagger-alef"
ALL_MARKS[TATWEEL] = "tatweel"

_NAME_BY_CHAR = dict(ALL_MARKS)
_NAME_BY_CHAR.update({char: "quranic" for char in QURANIC})


def _require_str(value, name: str) -> None:
    if not isinstance(value, str):
        raise TypeError("%s() expects a str, got %s" % (name, type(value).__name__))


def _require_bool(value, func: str, name: str) -> None:
    # A flag that is not a real bool is refused rather than read by its truthiness: "no",
    # "false" and 1 from a config file would otherwise all mean yes.
    if not isinstance(value, bool):
        kind = type(value)
        # numpy.bool_ is also called "bool", so name its module to keep the message readable.
        shown = kind.__name__ if kind.__module__ == "builtins" else "%s.%s" % (kind.__module__, kind.__qualname__)
        raise TypeError("%s() expects %s to be a bool, got %s" % (func, name, shown))


def _is_arabic_letter(char: str) -> bool:
    code = ord(char)
    return char not in _NAME_BY_CHAR and (
        0x0621 <= code <= 0x064A or 0x066E <= code <= 0x06D3 or 0x06FA <= code <= 0x06FC
    )


def has_marks(text: str) -> bool:
    """True when ``text`` carries at least one mark, of any kind."""
    _require_str(text, "has_marks")
    return any(char in _NAME_BY_CHAR for char in text)


def count_marks(text: str) -> dict:
    """Count each mark by name, so a decision about them can be made with numbers.

    Marks with no special name are counted under ``"quranic"``. Names with a zero count are
    left out, so an empty dict means there are no marks at all.
    """
    _require_str(text, "count_marks")
    counts = {}
    for char in text:
        name = _NAME_BY_CHAR.get(char)
        if name is not None:
            counts[name] = counts.get(name, 0) + 1
    return counts


def strip_marks(text: str, quranic: bool = True, tatweel: bool = True, dagger_alef: bool = True) -> str:
    """Remove the marks and keep the letters.

    The three flags decide how far to go: ``quranic`` covers the annotation marks, ``tatweel``
    the stretching character, and ``dagger_alef`` the superscript alef, which is a vowel sign
    in form but a letter in sound. Letters are never touched.
    """
    _require_str(text, "strip_marks")
    _require_bool(quranic, "strip_marks", "quranic")
    _require_bool(tatweel, "strip_marks", "tatweel")
    _require_bool(dagger_alef, "strip_marks", "dagger_alef")
    drop = set(VOWELS)
    if quranic:
        drop.update(QURANIC)
    if tatweel:
        drop.add(TATWEEL)
    if dagger_alef:
        drop.add(DAGGER_ALEF)
    text = unicodedata.normalize("NFC", text)
    return "".join(char for char in text if char not in drop)


def dagger_alef_to_alef(text: str) -> str:
    """Write the superscript alef out as a full alef, which is how it is pronounced."""
    _require_str(text, "dagger_alef_to_alef")
    return text.replace(DAGGER_ALEF, "\u0627")


def vowelisation(text: str) -> float:
    """The share of Arabic letters carrying a short vowel or tanween, from 0 to 1.

    Each letter counts at most once. Sukun, shadda, dagger alef, Quranic annotations and
    tatweel remain in the mark statistics but do not count as vowels or letters here.
    Marks without a preceding Arabic letter do not contribute to the ratio.
    """
    _require_str(text, "vowelisation")
    letters = 0
    vowelled = 0
    needs_vowel = False
    for char in text:
        if _is_arabic_letter(char):
            letters += 1
            needs_vowel = True
        elif char in _SHORT_VOWELS:
            if needs_vowel:
                vowelled += 1
                needs_vowel = False
        elif char not in _NAME_BY_CHAR and not unicodedata.combining(char):
            needs_vowel = False
    return vowelled / letters if letters else 0.0


def is_vowelised(text: str, threshold: float = 0.3) -> bool:
    """True when the share of vowelled Arabic letters reaches ``threshold``."""
    if isinstance(threshold, bool) or not isinstance(threshold, numbers.Real):
        raise TypeError(
            "is_vowelised() expects threshold to be a real number, got %s"
            % type(threshold).__name__
        )
    if not (0 < threshold <= 1):
        raise ValueError(
            "is_vowelised() expects threshold to be in (0, 1], got %r" % (threshold,)
        )
    return vowelisation(text) >= threshold


def canonical(text: str) -> str:
    """Put the marks in Unicode's canonical order.

    Two keyboards can write the same word with the shadda before or after its vowel. NFC
    orders the marks by combining class, which makes the two spellings compare equal and hash
    the same, and that is what any comparison should run on first.
    """
    _require_str(text, "canonical")
    return unicodedata.normalize("NFC", text)


def shadda_first(text: str) -> str:
    """Write the shadda before the vowel that follows it.

    Some publishers set the shadda directly over the letter with the vowel above it, which in
    encoded order is the shadda first. This is a presentation choice, not a correctness one:
    :func:`canonical` is the order that matters for comparison.
    """
    _require_str(text, "shadda_first")
    result = list(text)
    index = 0
    while index < len(result) - 1:
        if result[index] in VOWELS and result[index] != "\u0651" and result[index + 1] == "\u0651":
            result[index], result[index + 1] = result[index + 1], result[index]
            index += 2
            continue
        index += 1
    return "".join(result)


def describe(text: str) -> dict:
    """A summary of the marks in ``text``: what is there and how much of it is marked."""
    _require_str(text, "describe")
    counts = count_marks(text)
    letters = sum(1 for char in text if _is_arabic_letter(char))
    return {
        "letters": letters,
        "marks": sum(counts.values()),
        "by_name": counts,
        "vowelisation": round(vowelisation(text), 3),
        "has_marks": bool(counts),
    }
