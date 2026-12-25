"""One-line excuse for being late to work, written to /output/entry.txt.

The gate allows 1 to 140 characters on a single line. The excuse plays
off a modern workplace annoyance: the smart lock that locks its owner
out with a software update and an identity check.
"""

import os

LINE = (
    "Sorry I'm late: my smart lock updated overnight, then made me "
    "pass a captcha to prove that I live here."
)


def main():
    assert 1 <= len(LINE) <= 140, len(LINE)
    assert "\n" not in LINE
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
        fh.write(LINE)
    print(len(LINE), "characters")


if __name__ == "__main__":
    main()
