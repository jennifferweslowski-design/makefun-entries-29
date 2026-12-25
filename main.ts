// Reverse every line of a text file, code point by code point.
//
// Reads the one test file in the input directory and writes the
// answer in the output directory under the same name with .out.
// A line ends at LF and at nothing else: CR, tabs and every other
// character are reversed with their line. Spreading a string walks
// it by code points, so a character past U+FFFF stays whole while a
// combining mark moves with the reversal, exactly as specified.
// Every reversed line is followed by one LF, the last one too, and
// an empty input gives an empty answer.

const fs = require("fs");
const path = require("path");

const inputDir = process.env.MAKEFUN_INPUT_DIR || "/input";
const outputDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";

const name = fs
  .readdirSync(inputDir)
  .find((entry) => entry.endsWith(".in"));
const text = fs.readFileSync(path.join(inputDir, name), "utf8");

let lines = [];
if (text.length > 0) {
  lines = text.split("\n");
  if (text.endsWith("\n")) {
    lines.pop();
  }
}

const answer = lines
  .map((line) => [...line].reverse().join(""))
  .join("\n");

fs.mkdirSync(outputDir, { recursive: true });
const outName = name.replace(/\.in$/, ".out");
fs.writeFileSync(
  path.join(outputDir, outName),
  lines.length > 0 ? answer + "\n" : ""
);
