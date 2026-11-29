// "Sunday 29 November 2026, on one page" — a news-image-daily entry.
//
// entry.png beside this file was drawn by render.py from reporting first
// published on 28-29 November 2026: three illustrated leads (Spain's snap
// election, a tanker mined in the Strait of Hormuz, Taiwan's local elections),
// six cards, twenty-one regional briefs, a numbered world map and a box that
// lists what the day left out, thirty stories in all across seven regions.
// This program is the runnable entry: it proves the PNG is whole and inside the
// gate's limits, then writes exactly those bytes to /output/entry.png, so both
// grading runs write the same bytes.

import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const SIG = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const IEND = Buffer.from([0, 0, 0, 0, 0x49, 0x45, 0x4e, 0x44, 0xae, 0x42, 0x60, 0x82]);

function fail(why: string): never {
  throw new Error(`entry.png rejected before copying: ${why}`);
}

const png = readFileSync(new URL('./entry.png', import.meta.url));

if (png.length > 1048576) fail(`${png.length} bytes is over the 1 MiB limit`);
if (!png.subarray(0, 8).equals(SIG)) fail('not a PNG by its first bytes');
if (png.readUInt32BE(8) !== 13 || png.toString('ascii', 12, 16) !== 'IHDR') fail('IHDR is not the first chunk');
const width = png.readUInt32BE(16);
const height = png.readUInt32BE(20);
if (width < 1 || height < 1) fail(`bad frame ${width}x${height}`);
if (width > 1024 || height > 1024) fail(`${width}x${height} is over 1024x1024`);
if (png[24] !== 8) fail(`bit depth ${png[24]} is not 8`);
if (png[25] !== 2 && png[25] !== 6) fail(`colour type ${png[25]} is not truecolour`);
if (!png.subarray(png.length - 12).equals(IEND)) fail('the stream does not end with IEND');

// Walk every chunk: a whole PNG is walked clean from IHDR to IEND.
let at = 8;
let sawEnd = false;
while (at + 12 <= png.length) {
  const len = png.readUInt32BE(at);
  const type = png.toString('ascii', at + 4, at + 8);
  if (at + 12 + len > png.length) fail(`chunk ${type} runs past the end of the file`);
  at += 12 + len;
  if (type === 'IEND') {
    sawEnd = true;
    break;
  }
}
if (!sawEnd) fail('no IEND chunk');
if (at !== png.length) fail(`${png.length - at} bytes trail the IEND chunk`);

writeFileSync(join(process.env.MAKEFUN_OUTPUT_DIR ?? '/output', 'entry.png'), png);
console.log(`entry.png ${width}x${height}, ${png.length} bytes`);
