// Whitespace squeezer: one pass over the bytes, nothing else.
//
// Every run of spaces and tabs between two other characters of a
// line becomes one space; a run at the start or the end of a line is
// removed; LFs pass through untouched, exactly as many as came in.
// The pass works on the raw Buffer: a blank is only remembered, and
// it is written as a single space only when a real character follows
// on the same line, which trims both ends of every line for free and
// never materialises a run, however long. The output can only be
// shorter than the input, so one same-size Buffer holds it.

const fs = require("fs");
const path = require("path");

const inputDir = process.env.MAKEFUN_INPUT_DIR || "/input";
const outputDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";

const name = fs
  .readdirSync(inputDir)
  .find((entry) => entry.endsWith(".in"));
const data = fs.readFileSync(path.join(inputDir, name));

const out = Buffer.allocUnsafe(data.length);
const n = data.length;
let w = 0;
let i = 0;
let pendingBlank = false;
let lineStart = true;

while (i < n) {
  const b = data[i];
  if (b === 32 || b === 9) {
    pendingBlank = true;
    i++;
  } else if (b === 10) {
    pendingBlank = false;
    lineStart = true;
    out[w++] = 10;
    i++;
  } else {
    if (pendingBlank && !lineStart) {
      out[w++] = 32;
    }
    pendingBlank = false;
    lineStart = false;
    // Copy the whole ordinary stretch up to the next blank or LF in
    // one set: most bytes of a real file travel this fast path.
    let j = i + 1;
    while (j < n) {
      const c = data[j];
      if (c === 32 || c === 9 || c === 10) {
        break;
      }
      j++;
    }
    out.set(data.subarray(i, j), w);
    w += j - i;
    i = j;
  }
}

fs.mkdirSync(outputDir, { recursive: true });
const outName = name.replace(/\.in$/, ".out");
fs.writeFileSync(path.join(outputDir, outName), out.subarray(0, w));
