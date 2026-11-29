"""Check that entry.png is a whole, gate-legal PNG: signature, IHDR, every chunk's
CRC, the size limit, and the IEND trailer. Exits 1 with a reason when it is not.
"""
import struct
import sys
import zlib
from pathlib import Path

LIMIT = 1024 * 1024
path = Path(sys.argv[1] if len(sys.argv) > 1 else 'repo/entry.png')
raw = path.read_bytes()
fails = []


def check(ok, why):
    print(('PASS  ' if ok else 'FAIL  ') + why)
    if not ok:
        fails.append(why)


check(raw[:8] == b'\x89PNG\r\n\x1a\n', 'PNG signature on the first 8 bytes')
check(len(raw) <= LIMIT, 'file is %d bytes, limit %d' % (len(raw), LIMIT))

at = 8
chunks = []
while at + 12 <= len(raw):
    length = struct.unpack('>I', raw[at:at + 4])[0]
    kind = raw[at + 4:at + 8]
    body = raw[at + 8:at + 8 + length]
    crc = raw[at + 8 + length:at + 12 + length]
    if len(body) != length or len(crc) != 4:
        fails.append('chunk %r runs past the end of the file' % kind)
        break
    good = zlib.crc32(kind + body) & 0xFFFFFFFF == struct.unpack('>I', crc)[0]
    chunks.append((kind.decode('ascii', 'replace'), length, good))
    at += 12 + length
    if kind == b'IEND':
        break

check(chunks and chunks[0][0] == 'IHDR', 'IHDR is the first chunk')
check([c[0] for c in chunks][-1:] == ['IEND'], 'IEND closes the stream')
check(all(c[2] for c in chunks), 'every chunk CRC checks out (%d chunks)' % len(chunks))
check(at == len(raw), 'no trailing bytes after IEND (%d left)' % (len(raw) - at))

if chunks and chunks[0][0] == 'IHDR':
    w, h, depth, colour = struct.unpack('>IIBB', raw[16:26])
    check((w, h) == (1024, 1024), 'frame is %dx%d' % (w, h))
    check(depth == 8 and colour in (2, 6), 'bit depth %d, colour type %d' % (depth, colour))

idat = b''.join(raw[at2 + 8:at2 + 8 + struct.unpack('>I', raw[at2:at2 + 4])[0]]
                for at2 in [])  # placeholder, filled below
idat = b''
at = 8
while at + 12 <= len(raw):
    length = struct.unpack('>I', raw[at:at + 4])[0]
    if raw[at + 4:at + 8] == b'IDAT':
        idat += raw[at + 8:at + 8 + length]
    at += 12 + length
    if raw[at - 8:at - 4] == b'IEND':
        break
try:
    pixels = zlib.decompress(idat)
    check(len(pixels) == 1024 * (1 + 1024 * 3), 'image data inflates to %d bytes' % len(pixels))
except zlib.error as exc:
    check(False, 'image data inflates: %s' % exc)

print('image:', path, len(raw), 'bytes')
print('RESULT:', 'OK' if not fails else 'FAILED %d' % len(fails))
sys.exit(1 if fails else 0)
