# Changelog

## Unreleased

### Changed

- `strip_marks` refuses a `quranic`, `tatweel` or `dagger_alef` flag that is not a real bool
  with a `TypeError` naming the flag, instead of reading `"no"` or `1` by truthiness. This
  breaks a call that passed `0`, `1` or a `numpy.bool_`: pass `bool(value)` instead.
- `has_marks` and `dagger_alef_to_alef` raise the module's `TypeError` for a non-string.
  `has_marks` used to accept any iterable of characters, such as a list.

### Fixed

- `vowelisation` counts Arabic letters carrying a short vowel or tanween once each, instead
  of counting every mark. Sukun, shadda, dagger alef, Quranic marks and tatweel stay in the
  mark statistics without inflating the ratio or the letter count. Orphan marks are ignored
  by the ratio. The default `is_vowelised` threshold stays at 0.3; tuned thresholds should be
  re-checked against the corrected score.
- `strip_marks` normalises to NFC before it strips, so a decomposed alef with a madda above
  (`U+0627 U+0653`) keeps its letter instead of collapsing to a bare alef.

## 0.1.0

- `strip_marks` removes the vowels, the tanween, the sukun, the shadda, the Quranic annotation
  marks, the tatweel and the superscript alef, with a flag for each group.
- `count_marks` and `has_marks` name and count what is there.
- `vowelisation`, `is_vowelised` and `describe` say how much of the text is marked.
- `canonical` puts the marks in Unicode canonical order so two spellings compare equal;
  `shadda_first` moves the shadda before its vowel for publishers who set it that way.
- `dagger_alef_to_alef` writes the superscript alef out as a full alef.
- A command line for all of it.
