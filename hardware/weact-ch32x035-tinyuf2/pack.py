from pathlib import Path
import struct,zlib
def pack(data):
    assert 0<len(data)<=0x9700
    data+=b'\xff'*(-len(data)%256)
    n=len(data)//256
    crc=zlib.crc32(data)
    return b''.join(struct.pack('<8I256sI216xI',0x0a324655,0x9e5d5157,0x2000,
        0x6000+i*256,256,i,n,0xa735f806,data[i*256:i*256+256],crc,0x0ab16f30)
        for i in range(n))
if __name__=='__main__':
    assert 0<Path('loader.bin').stat().st_size<=0x6000
    Path('ATLAS-Voltmeter.uf2').write_bytes(pack(Path('meter.bin').read_bytes()))
