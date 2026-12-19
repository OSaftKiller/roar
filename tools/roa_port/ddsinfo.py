import struct,sys,os
def info(p):
    d=open(p,'rb').read(148)
    h,w=struct.unpack('<II',d[12:20]); mips=struct.unpack('<I',d[28:32])[0]
    four=d[84:88]
    fmt=four.decode('latin1')
    if four==b'DX10': fmt='DX10:%d'%struct.unpack('<I',d[128:132])[0]
    elif four==b'\0\0\0\0':
        bits=struct.unpack('<I',d[88:92])[0]; fmt='RGB%dbit'%bits
    return f'{w}x{h} mips={mips} {fmt}'
for p in sys.argv[1:]:
    print(info(p), p[-70:])
