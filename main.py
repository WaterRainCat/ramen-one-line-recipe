#!/usr/bin/env python3
"""One-Line Recipe for the Perfect Bowl of Ramen.

Prints the recipe (with a short simmering animation) and writes the
exact line to ``entry.txt``. The line is validated against the
competition gate (1-200 characters, one line, one sentence) before
anything is written, and the written file is read back and compared
verbatim. Pass ``--check`` to validate and report the character
count without writing anything.

Environment variables:
    MAKEFUN_OUTPUT_DIR: directory for ``entry.txt`` (default ``/output``;
        created if missing).
    MAKEFUN_QUIET: set to ``1``/``true``/``yes`` to skip the animation,
        same as passing ``--quiet``.
"""

import argparse
import os
import sys
import time
from pathlib import Path

MAX_CHARS = 200  # competition gate: entry.txt must be 1-200 characters

RECIPE = (
    "Simmer 4 split wings, ginger/scallion, 600ml water 25min, skim/strain; "
    "whisk in 2T miso,1T soy,1t sesame oil; boil 90g wavy noodles 2min, "
    "drain in; top 6-min egg, leftover pork, garlic-oil ice cube."
)


# (step text, pause after printing it) -- same order as the recipe:
# broth, tare, noodles, then toppings with the garlic-oil ice cube
# melting over everything at the end.
STEPS = (
    ("Simmering split wings, skimming, straining...", 0.35),
    ("Whisking in the miso-soy-sesame tare...", 0.4),
    ("Boiling the wavy noodles, draining them in...", 0.45),
    ("Topping with egg, leftover pork, garlic-oil ice cube...", 0.55),
)


def _quiet_requested(cli_quiet: bool) -> bool:
    """--quiet wins; otherwise honour MAKEFUN_QUIET=1/true/yes."""
    if cli_quiet:
        return True
    return os.environ.get("MAKEFUN_QUIET", "").strip().lower() in {"1", "true", "yes"}


def validate_entry() -> int:
    """Check RECIPE against the gate; return its character count.

    Fails fast (before any file is written) if the line is empty, over
    the limit, padded, multi-line, or not a single sentence.
    """
    problems = []
    if not 1 <= len(RECIPE) <= MAX_CHARS:
        problems.append(f"{len(RECIPE)} characters, gate is 1-{MAX_CHARS}")
    if RECIPE != RECIPE.strip():
        problems.append("leading/trailing whitespace")
    if "\n" in RECIPE or "\r" in RECIPE:
        problems.append("not a single line")
    if "\t" in RECIPE or "  " in RECIPE or any(ord(ch) < 32 for ch in RECIPE):
        problems.append("tab, double space, or control character")
    if not RECIPE.endswith(".") or RECIPE.count(".") != 1 or "!" in RECIPE or "?" in RECIPE:
        problems.append("not a single sentence ending in one period")
    # Every element the brief asks for must survive future edits:
    # broth + time, tare, noodles + time, toppings, and the trick.
    for fragment in ("600ml", "25min", "sesame oil", "90g wavy noodles 2min",
                     "6-min egg", "leftover pork", "garlic-oil ice cube"):
        if fragment not in RECIPE:
            problems.append(f"missing required element: {fragment!r}")
    if problems:
        print(f"error: invalid entry: {'; '.join(problems)}", file=sys.stderr)
        raise SystemExit(1)
    return len(RECIPE)


def write_entry() -> Path:
    """Write RECIPE verbatim to entry.txt; exit cleanly on I/O errors."""
    validate_entry()
    # An empty/whitespace MAKEFUN_OUTPUT_DIR means "unset", not a
    # directory literally named with spaces.
    output_dir = Path((os.environ.get("MAKEFUN_OUTPUT_DIR") or "").strip() or "/output")
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        target = output_dir / "entry.txt"
        target.write_text(RECIPE, encoding="utf-8")
        if target.read_text(encoding="utf-8") != RECIPE:
            print(f"error: {target} does not match the recipe verbatim", file=sys.stderr)
            raise SystemExit(1)
    except OSError as exc:
        print(f"error: cannot write entry.txt under {output_dir}: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    return target


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Print the one-line ramen recipe and write it to entry.txt.",
        epilog="Set MAKEFUN_OUTPUT_DIR to choose where entry.txt goes (default /output); "
        "MAKEFUN_QUIET=1 also skips the animation.",
    )
    parser.add_argument("--quiet", action="store_true", help="skip the animation, print only the recipe")
    parser.add_argument("--check", action="store_true", help="validate the line and report its length; write nothing")
    args = parser.parse_args(argv)

    if args.check:
        print(f"ok: {validate_entry()}/{MAX_CHARS} characters")
        return

    if not _quiet_requested(args.quiet):
        for step, pause in STEPS:
            print(f"[...] {step}", flush=True)
            time.sleep(pause)
        print("[...] Bowl ready: rich, glossy, slurpable.", flush=True)
        print()
    print(f'🍜 "{RECIPE}"')
    write_entry()


if __name__ == "__main__":
    main()
