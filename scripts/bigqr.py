import os, zlib, struct, sys

SRC = "/opt/QQ/resources/app/app_launcher/napcat/cache/qrcode.png"
ROOT = os.environ.get("AQI_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = ROOT + "/qr/big.png"
SCALE = 6

data = open(SRC, "rb").read()
pos, idat, w = 8, b"", 0
while pos < len(data):
    ln = struct.unpack(">I", data[pos:pos+4])[0]
    typ = data[pos+4:pos+8]
    body = data[pos+8:pos+8+ln]
    if typ == b"IHDR":
        w, h = struct.unpack(">II", body[:8])
    elif typ == b"IDAT":
        idat += body
    pos += 12 + ln

raw = zlib.decompress(idat)
stride = (w + 7) // 8          # 1-bit rows, byte aligned
rows, prev, i = [], bytearray(stride), 0
for y in range(h):
    ft = raw[i]; i += 1
    line = bytearray(raw[i:i+stride]); i += stride
    if ft == 1:
        for x in range(1, stride): line[x] = (line[x] + line[x-1]) & 255
    elif ft == 2:
        for x in range(stride): line[x] = (line[x] + prev[x]) & 255
    elif ft == 3:
        for x in range(stride): line[x] = (line[x] + ((line[x-1] if x else 0) + prev[x]) // 2) & 255
    elif ft == 4:
        for x in range(stride):
            a = line[x-1] if x else 0; b = prev[x]; c = prev[x-1] if x else 0
            p = a + b - c; pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
            pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
            line[x] = (line[x] + pr) & 255
    rows.append(line); prev = line

# 1-bit -> pixel rows -> 放大
big = []
for line in rows:
    px = [(line[x >> 3] >> (7 - (x & 7))) & 1 for x in range(w)]
    row = bytearray()
    for p in px:
        row += (b"\xff" if p else b"\x00") * SCALE
    for _ in range(SCALE):
        big.append(bytes(row))

W = w * SCALE
out = bytearray()
for r in big:
    out += b"\x00" + r

def chunk(t, b):
    return struct.pack(">I", len(b)) + t + b + struct.pack(">I", zlib.crc32(t + b) & 0xffffffff)

png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, len(big), 8, 0, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(bytes(out), 9))
png += chunk(b"IEND", b"")
open(OUT, "wb").write(png)
print("wrote", OUT, W, "x", len(big), len(png), "bytes")
