# shamy-tashkeel

[![PyPI version](https://img.shields.io/pypi/v/shamy-tashkeel.svg)](https://pypi.org/project/shamy-tashkeel/)
[![Python versions](https://img.shields.io/pypi/pyversions/shamy-tashkeel.svg)](https://pypi.org/project/shamy-tashkeel/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![tests](https://github.com/omarelshamy25x/shamy-tashkeel/actions/workflows/tests.yml/badge.svg)](https://github.com/omarelshamy25x/shamy-tashkeel/actions/workflows/tests.yml)
[![docs](https://img.shields.io/badge/docs-shamy%20hub-d7613c)](https://omarelshamy25x.github.io/shamy/)

Name, count, order and remove the Arabic vowel marks.

عدّ التشكيل وترتيبه وإزالته من النص العربي.

Arabic is written either bare (`محمد`) or with the short vowels marked (`مُحَمَّد`). The marks
carry information, and they also break exact matching, sorting and a naive diff, so most
processing starts by removing them. Doing that well means knowing what you removed and how much
of the text carried marks, which is what this library is for.

```python
>>> from shamy_tashkeel import strip_marks, count_marks, vowelisation
>>> strip_marks("مُحَمَّد")
'محمد'
>>> count_marks("مُحَمَّد")
{'damma': 1, 'fatha': 2, 'shadda': 1}
>>> vowelisation("مُحَمَّد")
0.75
```

Pure Python, no dependencies, no network. Python 3.8 and up.

## Install

```
pip install shamy-tashkeel
```

Or clone it and `pip install -e .` for development.

The other libraries in this family: shamy-arabic-nlp (normalization and Arabizi), shamy-huruf (spelling folding), shamy-tashkeel (vowel marks), shamy-tashih (typo repair), shamy-tarqim (punctuation), shamy-taqsim (clitics), shamy-arqam (digits and numbers), shamy-hijri (Umm al-Qura dates), shamy-waqt (relative time), shamy-jadwal (tables).

## What it does

`strip_marks(text)` removes the short vowels, the tanween, the sukun, the shadda, the Quranic
annotation marks, the tatweel and the superscript alef, and keeps every letter. Three flags
narrow it: `quranic=False`, `tatweel=False`, `dagger_alef=False`. Each flag must be a real
`True` or `False`; anything else, such as the string `"no"` or the number `1`, raises `TypeError`.

`count_marks(text)` returns a dict of mark name to count, so a decision about them is made with
numbers instead of a guess. `has_marks(text)` answers the yes/no.

`vowelisation(text)` is the share of Arabic letters carrying at least one short vowel or
tanween, from 0 to 1. Each letter counts once, even with multiple marks. Sukun, shadda,
dagger alef, Quranic annotations and tatweel do not increase the ratio, but `count_marks()`
and `describe()` still count them by name. Orphan marks do not count as vowelled letters.
`is_vowelised(text, threshold=0.3)` turns the ratio into a decision. The default stays at
0.3; callers with a tuned threshold should re-check it against the corrected letter-based
score. `describe(text)` returns the whole summary as one dict.

`canonical(text)` puts the marks in Unicode's canonical order with NFC. Two keyboards can write
the same word with the shadda before or after its vowel; after `canonical` the two compare
equal and hash the same, which is what any comparison should run on first.
`shadda_first(text)` moves the shadda before its vowel instead, for the publishers who set it
that way. That one is presentation, not correctness.

`dagger_alef_to_alef(text)` writes the superscript alef out as a full alef, which is how it is
pronounced.

## What it does not do

- **It does not add the marks.** Putting the right vowels on unvocalised Arabic needs a
  morphological model and a lexicon, which is a different project with a different failure
  mode. This library only takes marks off, counts them and orders them.
- **It does not decide whether a text should carry them.** That is an editorial choice about
  the reader, not a text-processing one.
- **It does not keep a mapping back to the original positions.** Stripping is one-way; if you
  need to highlight the original, keep the original string and compare keys.
- **It does not treat every combining mark in the block as a vowel.** Only the eight vowels and
  the named groups above are handled; an unassigned mark is left where it is rather than
  silently dropped.

## Command line

```
shamy-tashkeel "مُحَمَّد"             # remove the marks
shamy-tashkeel --count "مُحَمَّد"      # count them by name
shamy-tashkeel --describe "مُحَمَّد"   # the summary as JSON
shamy-tashkeel --vowelisation "..."    # how much of it is vocalised
shamy-tashkeel --dagger "هٰذا"         # write the superscript alef out
shamy-tashkeel --shadda-first "..."    # put the shadda before its vowel
shamy-tashkeel --keep-quranic "..."    # strip the vowels, keep the annotation marks
echo "مُحَمَّد" | shamy-tashkeel
```

## Contributing

Good first issues are labelled in the tracker. Tests are plain pytest, no network:

```
pip install -e .[test]
pytest
```

## License

MIT.
