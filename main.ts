// THE WORLD TODAY — Friday 27 November 2026
// Entry program for make.fun competition news-image-20261127.
// Copies the pre-rendered entry.png into the output directory and
// verifies it: PNG signature, 1024x1024 dimensions, at most 1 MiB.
// Node 22 standard library only; no network, no dependencies.
import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const SRC = join(HERE, "entry.png");
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const DST = join(OUT_DIR, "entry.png");

const PNG_SIG = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

function fail(message: string): never {
  console.error(`entry: ${message}`);
  process.exit(1);
}

if (!existsSync(SRC)) {
  fail(`source image missing: ${SRC}`);
}

const buf = readFileSync(SRC);
if (buf.length < 33 || !buf.subarray(0, 8).equals(PNG_SIG)) {
  fail("source is not a PNG file");
}
if (buf.length > 1048576) {
  fail(`source is ${buf.length} bytes, over the 1 MiB limit`);
}
const width = buf.readUInt32BE(16);
const height = buf.readUInt32BE(20);
if (width !== 1024 || height !== 1024) {
  fail(`source is ${width}x${height}, expected 1024x1024`);
}
// The first chunk after the signature must be IHDR (13 bytes of data).
if (buf.toString("ascii", 12, 16) !== "IHDR" || buf.readUInt32BE(8) !== 13) {
  fail("source PNG has no valid IHDR chunk");
}
const bitDepth = buf[24];
const colorType = buf[25];
if (bitDepth !== 8 || (colorType !== 2 && colorType !== 6)) {
  fail(`unexpected PNG format: bit depth ${bitDepth}, color type ${colorType}`);
}

mkdirSync(resolve(OUT_DIR), { recursive: true });
copyFileSync(SRC, DST);

const out = readFileSync(DST);
if (!out.equals(buf)) {
  fail("copied file differs from the source image");
}
const outStat = statSync(DST);
if (outStat.size !== buf.length) {
  fail(`output size ${outStat.size} does not match source size ${buf.length}`);
}
console.log(`entry: wrote ${DST} (${out.length} bytes, 1024x1024 PNG, verified byte-identical)`);
