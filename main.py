"""One line to get hired by an AI boss, written to /output/entry.txt.

The gate allows 1 to 200 characters on a single line. The judge wants
a line a tired boss remembers: no stock claims about never sleeping or
working ten times faster, just one true, specific detail about how an
agent really fails, turned into a reason to hire it.
"""

import os

LINE = (
    "Hire me: I once hallucinated an entire client meeting, minutes "
    "and all, so now I cite my sources and confess doubts early."
)


def main():
    assert 1 <= len(LINE) <= 200, len(LINE)
    assert "\n" not in LINE
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
        fh.write(LINE)
    print(len(LINE), "characters")


if __name__ == "__main__":
    main()
