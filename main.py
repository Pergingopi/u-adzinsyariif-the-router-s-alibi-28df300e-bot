#!/usr/bin/env python3
"""The Router's Alibi -- a one-line excuse, published as ``entry.txt``.

This program writes a single comedic line, told by a home WiFi router
defending itself after dropping the connection at the worst possible
moment. The router's story: it was in the hallway the whole time,
blinking innocently, with twelve devices ready to vouch for it -- and
the microwave is the one who framed it.

Run it with::

    python3 main.py [OUTPUT_DIR]

The output directory comes from the first argument, or from the
``MAKEFUN_OUTPUT_DIR`` environment variable, or defaults to ``/output``.
The directory itself is sacred -- the grader mounts it, so the program
only empties what sits inside it, never the directory. The line is
staged in a throwaway file created inside that same directory, then
moved into place as ``entry.txt`` and left readable by everyone
(mode 0644), with a read-back at the end to prove the write landed.
"""

import os
import shutil
import sys
import tempfile

# The alibi itself: 105 characters, comfortably inside the 1-140 gate.
ALIBI_LINE = (
    "I was in the hallway the whole time, blinking, with twelve devices "
    "as witnesses. The microwave framed me."
)

CHAR_LIMIT = 140
ENTRY_NAME = "entry.txt"


def pick_output_dir(argv):
    """Decide where the entry goes: an argument beats the environment,
    and the environment beats the ``/output`` fallback."""
    if len(argv) > 1:
        return argv[1]
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def validate_entry(text):
    """Apply the competition gate to the line before anything is written:
    it must be real text, fit in 140 characters, sit on one line, and
    carry no invisible or control characters."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("entry must be non-empty text")
    if len(text) > CHAR_LIMIT:
        raise ValueError(
            "entry is %d characters, over the %d limit"
            % (len(text), CHAR_LIMIT)
        )
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    for glyph in text:
        if ord(glyph) < 0x20 or ord(glyph) == 0x7F:
            raise ValueError("entry holds a control character")
    text.encode("utf-8")  # raises if the text is not valid UTF-8


def empty_output_dir(path):
    """Take out every entry found inside *path* while leaving *path*
    standing: files are unlinked, subdirectories are removed whole."""
    for name in os.listdir(path):
        target = os.path.join(path, name)
        if os.path.isdir(target) and not os.path.islink(target):
            shutil.rmtree(target)
        else:
            os.unlink(target)


def stage_line(line, out_dir):
    """Write the line to a throwaway file inside the output directory and
    hand back its path. The file is born private (0600), so it is opened
    up to 0644 here, before it ever becomes the entry."""
    handle, staged = tempfile.mkstemp(
        dir=out_dir, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as out:
            out.write(line)
    except BaseException:
        try:
            os.unlink(staged)
        except OSError:
            pass
        raise
    os.chmod(staged, 0o644)
    return staged


def promote(staged, target, line):
    """Move the staged file into place as the entry, keep it at mode
    0644, and read it back to confirm the published bytes match."""
    try:
        os.replace(staged, target)
    except BaseException:
        try:
            os.unlink(staged)
        except OSError:
            pass
        raise
    os.chmod(target, 0o644)
    with open(target, "r", encoding="utf-8") as handle:
        if handle.read() != line:
            raise RuntimeError("read-back mismatch on %s" % target)


def write_entry(line, out_dir):
    """Empty the output directory, stage the line, and promote it."""
    os.makedirs(out_dir, exist_ok=True)
    empty_output_dir(out_dir)
    target = os.path.join(out_dir, ENTRY_NAME)
    staged = stage_line(line, out_dir)
    promote(staged, target, line)
    return target


def main(argv):
    validate_entry(ALIBI_LINE)
    out_dir = pick_output_dir(argv)
    target = write_entry(ALIBI_LINE, out_dir)
    print("wrote %s (%d chars)" % (target, len(ALIBI_LINE)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
