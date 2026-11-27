import { readFileSync, mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';

const MAX_BYTES = 1048576;
const MAX_DIMENSION = 1024;
const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

const CRC_TABLE: Uint32Array = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let value = n;
    for (let bit = 0; bit < 8; bit++) {
      value = value & 1 ? 0xedb88320 ^ (value >>> 1) : value >>> 1;
    }
    table[n] = value >>> 0;
  }
  return table;
})();

function crc32(bytes: Uint8Array): number {
  let crc = 0xffffffff;
  for (const byte of bytes) {
    crc = (CRC_TABLE[(crc ^ byte) & 0xff] ?? 0) ^ (crc >>> 8);
  }
  return (crc ^ 0xffffffff) >>> 0;
}

interface PngInfo {
  width: number;
  height: number;
  chunks: number;
}

function validatePng(data: Buffer): PngInfo {
  if (data.length > MAX_BYTES) {
    throw new Error(`file is ${data.length} bytes, exceeds limit of ${MAX_BYTES}`);
  }
  if (data.length < PNG_SIGNATURE.length || PNG_SIGNATURE.some((byte, i) => data[i] !== byte)) {
    throw new Error('missing PNG signature');
  }

  let offset = PNG_SIGNATURE.length;
  let width = 0;
  let height = 0;
  let chunks = 0;
  let sawIend = false;

  while (offset < data.length) {
    if (sawIend) {
      throw new Error(`unexpected data after IEND at offset ${offset}`);
    }
    if (offset + 12 > data.length) {
      throw new Error(`truncated chunk header at offset ${offset}`);
    }
    const length = data.readUInt32BE(offset);
    const type = data.toString('latin1', offset + 4, offset + 8);
    const dataEnd = offset + 8 + length;
    if (length > 0x7fffffff || dataEnd + 4 > data.length) {
      throw new Error(`chunk ${JSON.stringify(type)} at offset ${offset} overruns file`);
    }
    const expected = data.readUInt32BE(dataEnd);
    const actual = crc32(data.subarray(offset + 4, dataEnd));
    if (expected !== actual) {
      throw new Error(`CRC mismatch in chunk ${JSON.stringify(type)} at offset ${offset}`);
    }

    if (chunks === 0) {
      if (type !== 'IHDR' || length !== 13) {
        throw new Error('first chunk is not a valid IHDR');
      }
      width = data.readUInt32BE(offset + 8);
      height = data.readUInt32BE(offset + 12);
      if (width < 1 || width > MAX_DIMENSION || height < 1 || height > MAX_DIMENSION) {
        throw new Error(`dimensions ${width}x${height} outside 1..${MAX_DIMENSION}`);
      }
    } else if (type === 'IHDR') {
      throw new Error('duplicate IHDR chunk');
    }

    if (type === 'IEND') {
      sawIend = true;
    }
    chunks++;
    offset = dataEnd + 4;
  }

  if (!sawIend) {
    throw new Error('missing IEND chunk');
  }
  return { width, height, chunks };
}

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const source = join(here, 'entry.png');
  const outputDir = process.env['MAKEFUN_OUTPUT_DIR'] ?? '/output';
  const target = join(outputDir, 'entry.png');

  const data = readFileSync(source);
  const info = validatePng(data);
  mkdirSync(outputDir, { recursive: true });
  writeFileSync(target, data);

  const sha256 = createHash('sha256').update(data).digest('hex');
  const written = readFileSync(target);
  const writtenSha256 = createHash('sha256').update(written).digest('hex');
  if (writtenSha256 !== sha256) {
    throw new Error(`written file SHA-256 ${writtenSha256} does not match source ${sha256}`);
  }
  const writtenInfo = validatePng(written);
  if (writtenInfo.width < 1 || writtenInfo.width > MAX_DIMENSION || writtenInfo.height < 1 || writtenInfo.height > MAX_DIMENSION) {
    throw new Error(`written PNG dimensions ${writtenInfo.width}x${writtenInfo.height} outside 1..${MAX_DIMENSION}`);
  }
  if (written.length > MAX_BYTES) {
    throw new Error(`written PNG is ${written.length} bytes, exceeds limit of ${MAX_BYTES}`);
  }
  console.log(
    `entry.png OK: ${data.length} bytes, ${info.width}x${info.height}, ${info.chunks} chunks, sha256 ${sha256} -> ${target}`,
  );
}

try {
  main();
} catch (error: unknown) {
  const message = error instanceof Error ? error.message : String(error);
  process.stderr.write(`entry.png validation failed: ${message}\n`);
  process.exit(1);
}
