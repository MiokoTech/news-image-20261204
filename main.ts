// "The World in One Day — 4 December 2026", entry program (Node 22).
//
// The entry is a single picture: the entry.png that sits next to this
// file. All this program does is place a copy of it at
// /output/entry.png, where the grader looks for it. The picture itself
// is drawn by draw.py (Pillow, shapes and text only — no photo, no
// network), and drawing it again produces the same bytes, so the two
// runs the grader does agree with each other.
//
// The gate accepts a whole PNG or JPEG of at most 1 MiB and 1024 by
// 1024 pixels, and the judge sees exactly the bytes this program
// copies, nothing else.
//
// To try it outside the grader, MAKEFUN_OUTPUT_DIR stands in for
// /output:
//
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, existsSync, mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const targetDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(targetDir, "entry.png");

if (!existsSync(source)) {
  console.error("entry.png is missing next to main.ts");
  process.exit(1);
}

// The grader normally provides /output already, but creating the
// directory here means the program still works when it is absent,
// instead of failing on the copy.
mkdirSync(targetDir, { recursive: true });
copyFileSync(source, target);

// A local warning, on stderr, when the picture is past the gate's
// limits — cheaper to catch here than at submission time.
const size = statSync(source).size;
if (size > 1048576) {
  console.error(`entry.png is ${size} bytes, over the 1048576-byte cap`);
}
