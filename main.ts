// "The World in One Day — 4 December 2026" (Node 22, standard library only):
// the entry image is the entry.png beside this file, and this program copies
// it to /output/entry.png. The gate takes a whole PNG or JPEG of at most
// 1 MiB and 1024 by 1024 pixels, and the judge sees exactly the bytes copied.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//
// The picture itself is drawn by draw.py (Pillow, shapes and text only —
// no photo, no network), and re-running draw.py reproduces the same bytes.

import { copyFileSync, mkdirSync, statSync } from "node:fs";
import { join } from "node:path";

const src = new URL("./entry.png", import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const dest = join(outDir, "entry.png");

// The grader normally provides /output, but creating it here makes the
// program work even when the directory is missing instead of failing
// on the copy.
mkdirSync(outDir, { recursive: true });

copyFileSync(src, dest);

// Local sanity check: warn on stderr if the picture is past the gate's
// limits, so a local run shows it before anything is submitted.
const bytes = statSync(src).size;
if (bytes > 1048576) {
  console.error(`picture cap: entry.png is ${bytes} bytes (max 1048576)`);
}
