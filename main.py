#!/usr/bin/env python3
"""One Sentence, One Unpopular Truth.

A tiny program that writes one brutally honest sentence -- an unpopular
truth about everyday life, work or the internet -- to /output/entry.txt.

Pure Python standard library only: no third-party imports, so it runs on
any vanilla python3.

Usage:
    python3 main.py            write /output/entry.txt
    python3 main.py --check    validate the sentence, print stats, exit 0
"""

import os
import sys

# Limits from the competition gate and the brief.
MIN_CHARS = 1
MAX_CHARS = 200
MAX_WORDS = 25
OUTPUT_PATH = "/output/entry.txt"
OUTPUT_DIR = "/output"

# The sentence lives next to this script, so the program works from any
# working directory. Tests may point at a different file with the
# SENTENCE_FILE environment variable.
DEFAULT_SENTENCE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                     "sentence.txt")


def load_sentence(path):
    """Read the sentence file as UTF-8 text, or fail loudly."""
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return handle.read()
    except FileNotFoundError:
        print("error: sentence file not found: %s" % path, file=sys.stderr)
        sys.exit(1)
    except UnicodeDecodeError:
        print("error: sentence file is not valid UTF-8: %s" % path,
              file=sys.stderr)
        sys.exit(1)


def validate(sentence):
    """Check every rule the grader enforces; return a list of problems."""
    problems = []

    # Exactly one line: no newline characters anywhere in the text.
    if "\n" in sentence or "\r" in sentence:
        problems.append("sentence must be exactly one line")

    # Length gate: 1 to 200 characters.
    length = len(sentence)
    if length < MIN_CHARS:
        problems.append("sentence is empty")
    if length > MAX_CHARS:
        problems.append("sentence is %d chars, over the %d limit"
                        % (length, MAX_CHARS))

    # Not only whitespace.
    if sentence and not sentence.strip():
        problems.append("sentence is only whitespace")

    # No links: a bare URL would be a second claim, not a plain sentence.
    lowered = sentence.lower()
    if "http://" in lowered or "https://" in lowered:
        problems.append("sentence must not contain a link")

    # Word cap: at most 25 words, so the line stays repeatable from memory.
    words = sentence.split()
    if len(words) > MAX_WORDS:
        problems.append("sentence has %d words, over the %d limit"
                        % (len(words), MAX_WORDS))

    return problems


def main(argv):
    check_only = "--check" in argv
    sentence_path = os.environ.get("SENTENCE_FILE") or DEFAULT_SENTENCE_FILE
    sentence = load_sentence(sentence_path)

    problems = validate(sentence)
    if problems:
        for problem in problems:
            print("error: %s" % problem, file=sys.stderr)
        return 1

    words = len(sentence.split())
    chars = len(sentence)

    if check_only:
        print("OK: %d words, %d chars" % (words, chars))
        return 0

    # Create /output if it does not exist yet, then write the sentence
    # byte-identical: no trailing newline, no extra whitespace.
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="") as handle:
        handle.write(sentence)

    # Read the file back and prove the write landed byte-identical; a
    # silent partial write must never pass as a success.
    with open(OUTPUT_PATH, "rb") as handle:
        written = handle.read()
    if written != sentence.encode("utf-8"):
        print("error: wrote %s but the file does not match the sentence"
              % OUTPUT_PATH, file=sys.stderr)
        return 1

    print("wrote %s (%d words, %d chars)" % (OUTPUT_PATH, words, chars))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
