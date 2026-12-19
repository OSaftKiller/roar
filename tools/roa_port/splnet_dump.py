"""Decode a Clausewitz binary .splnet into a readable token text (for analysis)."""
import struct, sys
data = open(sys.argv[1], 'rb').read()
lim = int(sys.argv[2]) if len(sys.argv) > 2 else 400
i = 0; out = []; depth = 0
while i < len(data) and len(out) < lim:
    t = struct.unpack_from('<H', data, i)[0]; i += 2
    if t == 0x0001: out.append('=')
    elif t == 0x0003: out.append('{'); depth += 1
    elif t == 0x0004: out.append('}'); depth -= 1
    elif t == 0x000c: out.append('i%d' % struct.unpack_from('<i', data, i)[0]); i += 4
    elif t == 0x0014: out.append('u%d' % struct.unpack_from('<I', data, i)[0]); i += 4
    elif t == 0x000d: out.append('f%.2f' % struct.unpack_from('<f', data, i)[0]); i += 4
    elif t == 0x000e: out.append('b%d' % data[i]); i += 1
    elif t in (0x000f, 0x0017):
        n = struct.unpack_from('<H', data, i)[0]; i += 2
        out.append('"%s"' % data[i:i + n].decode('latin1')); i += n
    elif t == 0x029c: out.append('L%d' % struct.unpack_from('<Q', data, i)[0]); i += 8
    else: out.append('#%04x' % t)
print(' '.join(out))
