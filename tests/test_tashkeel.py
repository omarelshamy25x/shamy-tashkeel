"""Tests for naming, counting, ordering and removing the Arabic vowel marks."""

import json
import os
import subprocess
import sys

import pytest

import shamy_tashkeel
from shamy_tashkeel import (
    ALL_MARKS,
    DAGGER_ALEF,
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

ENV = dict(os.environ, PYTHONIOENCODING="utf-8")

VOCALISED = "\u0645\u064f\u062d\u064e\u0645\u064e\u0651\u062f"  # مُحَمَّد
BARE = "\u0645\u062d\u0645\u062f"  # محمد


def _run(*args, **kwargs):
    """Run the CLI as UTF-8 in both directions, whatever the platform default is."""
    kwargs.pop("text", None)
    return subprocess.run(*args, env=ENV, encoding="utf-8", errors="replace", **kwargs)


def _points(text):
    return " ".join("%04X" % ord(char) for char in text)


# --- the names -------------------------------------------------------------


def test_the_eight_vowels_are_named():
    assert set(VOWELS.values()) == {
        "fatha", "damma", "kasra", "sukun", "shadda", "fathatan", "kasratan", "dammatan",
    }


def test_the_dagger_alef_and_the_tatweel_have_their_own_names():
    assert ALL_MARKS[DAGGER_ALEF] == "dagger-alef"
    assert ALL_MARKS[TATWEEL] == "tatweel"


# --- stripping -------------------------------------------------------------


def test_stripping_leaves_the_letters():
    assert strip_marks(VOCALISED) == BARE


def test_stripping_keeps_decomposed_alef_with_madda():
    assert strip_marks("\u0627\u0653") == "\u0622"

def test_stripping_keeps_decomposed_alef_with_hamza():
    assert strip_marks("\u0627\u0654") == "\u0623"

def test_stripping_still_removes_a_loose_mark():
    assert strip_marks("\u0645\u064e") == "\u0645"

def test_a_bare_word_is_unchanged():
    assert strip_marks(BARE) == BARE


def test_the_tatweel_can_stay():
    assert strip_marks("\u0643\u062a\u0627\u0628\u0640") == "\u0643\u062a\u0627\u0628"
    assert strip_marks("\u0643\u062a\u0627\u0628\u0640", tatweel=False) == "\u0643\u062a\u0627\u0628\u0640"


def test_the_superscript_alef_can_stay():
    assert strip_marks("\u0647\u0670\u0630\u0627") == "\u0647\u0630\u0627"
    assert strip_marks("\u0647\u0670\u0630\u0627", dagger_alef=False) == "\u0647\u0670\u0630\u0627"


def test_the_quranic_marks_can_stay():
    # The short vowels always go; the flag only decides about the annotation marks.
    text = "\u0645\u064e\u06e1\u062f"
    kept = strip_marks(text, quranic=False)
    assert "\u06e1" in kept
    assert "\u064e" not in kept
    assert strip_marks(text) == "\u0645\u062f"


def test_latin_text_is_untouched():
    assert strip_marks("hello, world") == "hello, world"


def test_stripping_rejects_a_non_string():
    with pytest.raises(TypeError):
        strip_marks(42)


@pytest.mark.parametrize("flag", ["quranic", "tatweel", "dagger_alef"])
@pytest.mark.parametrize("value", ["no", "false", 0, 1, None])
def test_a_flag_that_is_not_a_bool_is_refused(flag, value):
    with pytest.raises(TypeError, match=r"strip_marks\(\) expects %s to be a bool" % flag):
        strip_marks("\u0647\u0670\u0630\u0627", **{flag: value})


@pytest.mark.parametrize("flag", ["quranic", "tatweel", "dagger_alef"])
def test_true_and_false_keep_their_meaning(flag):
    text = "\u0647\u0670\u0630\u0627\u0640\u062f\u06e1"
    assert strip_marks(text, **{flag: True}) == strip_marks(text)
    kept = strip_marks(text, **{flag: False})
    char = {"quranic": "\u06e1", "tatweel": "\u0640", "dagger_alef": "\u0670"}[flag]
    assert char in kept
    assert char not in strip_marks(text)


@pytest.mark.parametrize("func", [has_marks, dagger_alef_to_alef])
def test_has_marks_and_dagger_alef_to_alef_reject_a_non_string(func):
    with pytest.raises(TypeError, match=r"%s\(\) expects a str, got NoneType" % func.__name__):
        func(None)


@pytest.mark.parametrize("bad", [None, 5, b"x"])
def test_canonical_rejects_a_non_string(bad):
    with pytest.raises(TypeError, match="canonical"):
        canonical(bad)


@pytest.mark.parametrize("bad", [None, 5, b"x"])
def test_shadda_first_rejects_a_non_string(bad):
    with pytest.raises(TypeError, match="shadda_first"):
        shadda_first(bad)


def test_the_dagger_alef_can_be_written_out():
    assert dagger_alef_to_alef("\u0647\u0670\u0630\u0627") == "\u0647\u0627\u0630\u0627"


# --- counting --------------------------------------------------------------


def test_the_marks_are_counted_by_name():
    assert count_marks(VOCALISED) == {"damma": 1, "fatha": 2, "shadda": 1}


def test_a_bare_word_has_no_marks_to_count():
    assert count_marks(BARE) == {}
    assert not has_marks(BARE)


def test_has_marks_sees_one():
    assert has_marks(VOCALISED)


def test_counting_rejects_a_non_string():
    with pytest.raises(TypeError):
        count_marks(None)


# --- how vocalised ---------------------------------------------------------


def test_a_fully_vocalised_word_scores_one():
    assert vowelisation(VOCALISED + "\u064c") == 1.0


@pytest.mark.parametrize(
    "text, expected, vocalised",
    [
        ("دْ", 0.0, False),
        ("دّ", 0.0, False),
        ("دَّرْس", 1 / 3, True),
        ("كِتَابْ", 0.5, True),
        ("دَرسه", 0.25, False),
        ("دََرس", 1 / 3, True),
        ("دٰ", 0.0, False),
        ("د\u06e1", 0.0, False),
        ("دـ", 0.0, False),
        ("َدرس", 0.0, False),
        ("د َرس", 0.0, False),
        ("aَدرس", 0.0, False),
    ],
)
def test_vowelisation_counts_letters_with_vowels(text, expected, vocalised):
    assert vowelisation(text) == pytest.approx(expected)
    assert is_vowelised(text) is vocalised


@pytest.mark.parametrize("vowel", "\u064b\u064c\u064d\u064e\u064f\u0650")
def test_each_short_vowel_and_tanween_marks_its_letter(vowel):
    assert vowelisation("د" + vowel) == 1.0


def test_mark_order_does_not_change_vowelisation():
    assert vowelisation(VOCALISED) == 0.75
    assert vowelisation(canonical(VOCALISED)) == 0.75
    assert vowelisation(shadda_first(VOCALISED)) == 0.75


def test_non_vowels_stay_in_the_mark_statistics():
    text = "د\u0652\u0651\u0670\u06e1\u0640"
    counts = {"sukun": 1, "shadda": 1, "dagger-alef": 1, "quranic": 1, "tatweel": 1}
    assert count_marks(text) == counts
    summary = describe(text)
    assert summary["by_name"] == counts
    assert summary["marks"] == 5
    assert summary["letters"] == 1
    assert summary["vowelisation"] == 0.0


def test_a_bare_word_scores_zero():
    assert vowelisation(BARE) == 0.0


def test_text_with_no_arabic_letters_scores_zero():
    assert vowelisation("hello") == 0.0
    assert vowelisation("") == 0.0


def test_is_vowelised_uses_a_threshold():
    assert is_vowelised(VOCALISED)
    assert not is_vowelised(BARE)


@pytest.mark.parametrize("bad", [-5, -0.1, 0, 0.0, 1.1, 2, 10, float("nan"), float("inf"), float("-inf")])
def test_is_vowelised_rejects_an_out_of_range_threshold(bad):
    with pytest.raises(ValueError, match=r"is_vowelised.*threshold"):
        is_vowelised(BARE, bad)


@pytest.mark.parametrize("bad", ["0.3", None, [0.3], True, False])
def test_is_vowelised_rejects_a_non_number_threshold(bad):
    with pytest.raises(TypeError, match=r"is_vowelised.*threshold"):
        is_vowelised(VOCALISED, bad)


def test_is_vowelised_valid_boundary_thresholds():
    assert is_vowelised(BARE, 1.0) is False
    assert is_vowelised(VOCALISED, 1.0) is False
    assert is_vowelised(VOCALISED + "\u064c", 1.0) is True
    assert is_vowelised(BARE, 0.001) is False
    assert is_vowelised(VOCALISED, 0.001) is True


def test_describe_summarises_the_marks():
    summary = describe(VOCALISED)
    assert summary["letters"] == 4
    assert summary["marks"] == 4
    assert summary["has_marks"] is True
    assert summary["vowelisation"] == 0.75
    assert summary["by_name"]["shadda"] == 1


# --- ordering --------------------------------------------------------------


def test_canonical_puts_two_mark_orders_into_one():
    # shadda then fatha, against fatha then shadda: the same word, typed two ways.
    first = "\u0645\u064f\u062d\u064e\u0645\u0651\u064e\u062f"
    second = "\u0645\u064f\u062d\u064e\u0645\u064e\u0651\u062f"
    assert first != second
    assert canonical(first) == canonical(second)


def test_shadda_first_moves_the_shadda_before_its_vowel():
    moved = shadda_first(canonical(VOCALISED))
    points = _points(moved)
    assert "0651 064E" in points
    assert "064E 0651" not in points


def test_shadda_first_is_idempotent():
    once = shadda_first(VOCALISED)
    assert shadda_first(once) == once


def test_shadda_first_leaves_a_bare_word_alone():
    assert shadda_first(BARE) == BARE


def test_shadda_first_does_not_change_the_letters():
    assert strip_marks(shadda_first(VOCALISED)) == strip_marks(VOCALISED)


# --- the package -----------------------------------------------------------


def test_the_docstring_examples_run():
    import doctest

    failures = doctest.testmod(shamy_tashkeel)
    assert failures.failed == 0


def test_the_version_is_declared():
    assert shamy_tashkeel.__version__ == "0.1.0"


# --- command line ----------------------------------------------------------


def test_the_cli_strips_by_default():
    out = _run([sys.executable, "-m", "shamy_tashkeel", VOCALISED], capture_output=True, check=True)
    assert out.stdout.strip() == BARE


def test_the_cli_counts():
    out = _run([sys.executable, "-m", "shamy_tashkeel", "--count", VOCALISED], capture_output=True, check=True)
    assert json.loads(out.stdout)["shadda"] == 1


def test_the_cli_describes():
    out = _run([sys.executable, "-m", "shamy_tashkeel", "--describe", VOCALISED], capture_output=True, check=True)
    assert json.loads(out.stdout)["marks"] == 4


def test_the_cli_prints_the_vowelisation():
    out = _run([sys.executable, "-m", "shamy_tashkeel", "--vowelisation", VOCALISED], capture_output=True, check=True)
    assert out.stdout.strip() == "0.750"


def test_the_cli_reads_standard_input():
    out = _run([sys.executable, "-m", "shamy_tashkeel"], input=VOCALISED + "\n", capture_output=True, check=True)
    assert out.stdout.strip() == BARE


def test_a_flag_from_another_library_is_named_with_its_module():
    class bool_:  # stands in for numpy.bool_, whose __name__ is also "bool" in numpy 2
        pass

    bool_.__module__ = "numpy"
    bool_.__qualname__ = "bool_"
    with pytest.raises(TypeError, match=r"got numpy\.bool_"):
        strip_marks("بَ", quranic=bool_())
