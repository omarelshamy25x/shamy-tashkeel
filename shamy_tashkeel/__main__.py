"""Command line entry point.

    shamy-tashkeel "مُحَمَّد"            remove the marks
    shamy-tashkeel --count "مُحَمَّد"     count them by name
    shamy-tashkeel --describe "..."       a summary as JSON
    shamy-tashkeel --vowelisation "..."   how much of the text is vocalised
    shamy-tashkeel --dagger "هٰذا"        write the superscript alef out
    shamy-tashkeel --shadda-first "..."   put the shadda before its vowel
"""

from __future__ import annotations

import argparse
import json
import sys

from . import (
    __version__,
    canonical,
    count_marks,
    dagger_alef_to_alef,
    describe,
    shadda_first,
    strip_marks,
    vowelisation,
)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="shamy_tashkeel",
        description="Name, count, order and remove the Arabic vowel marks.",
    )
    parser.add_argument("text", nargs="*", help="text to work on; reads standard input when empty")
    parser.add_argument("--count", action="store_true", help="count the marks by name")
    parser.add_argument("--describe", action="store_true", help="print a summary as JSON")
    parser.add_argument("--vowelisation", action="store_true", help="print the share of Arabic letters carrying a short vowel or tanween")
    parser.add_argument("--dagger", action="store_true", help="write the superscript alef out as a full alef")
    parser.add_argument("--shadda-first", action="store_true", help="put the shadda before its vowel")
    parser.add_argument("--canonical", action="store_true", help="put the marks in Unicode canonical order")
    parser.add_argument("--keep-quranic", action="store_true", help="keep the Quranic annotation marks when stripping")
    parser.add_argument("--keep-tatweel", action="store_true", help="keep the tatweel when stripping")
    parser.add_argument("--version", action="version", version="shamy-tashkeel " + __version__)
    args = parser.parse_args(argv)

    text = " ".join(args.text) if args.text else sys.stdin.read()
    if not text.strip():
        parser.error("nothing to work on: pass text or pipe it in")

    if args.count:
        result = json.dumps(count_marks(text), ensure_ascii=False, indent=2)
    elif args.describe:
        result = json.dumps(describe(text), ensure_ascii=False, indent=2)
    elif args.vowelisation:
        result = "%.3f" % vowelisation(text)
    elif args.dagger:
        result = dagger_alef_to_alef(text)
    elif args.shadda_first:
        result = shadda_first(text)
    elif args.canonical:
        result = canonical(text)
    else:
        result = strip_marks(text, quranic=not args.keep_quranic, tatweel=not args.keep_tatweel)

    sys.stdout.write(result if result.endswith("\n") else result + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
