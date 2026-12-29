"""Check an extracted ATLAS B2 distribution or the repository release directory."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import argparse
import io

NAME = 'StepLab-B-XIAO-Prototype-v0.3.zip'
EXPECTED = '77d6b00a2cb5e52a309b116934e4fdc479b526a032af8ebb519fb9acaa23a6d9'

def check(ok, what):
    if not ok:
        raise SystemExit('Mismatch: ' + what)

def manifest(data, read):
    for line in data.decode().splitlines():
        digest, name = line.split('  ', 1)
        check(Path(name).name == name, name)
        check(sha256(read(name)).hexdigest() == digest, name)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('location', type=Path, help='B2 ZIP or rev-b2 folder')
    args = parser.parse_args()
    root = args.location
    archive = root / NAME if root.is_dir() else root
    check(sha256(archive.read_bytes()).hexdigest() == EXPECTED, 'B2 outer ZIP')
    if root.is_dir():
        manifest((root / 'SHA256SUMS.txt').read_bytes(), lambda n: (root / n).read_bytes())
    with ZipFile(archive) as files:
        check(files.testzip() is None, 'outer ZIP CRC')
        manifest(files.read('CHECKSUMS.txt'), files.read)
        for name in files.namelist():
            if root.is_dir():
                check(files.read(name) == (root / name).read_bytes(), name)
            if name.endswith('.zip'):
                with ZipFile(io.BytesIO(files.read(name))) as nested:
                    check(nested.testzip() is None, name)
        with ZipFile(io.BytesIO(files.read('StepLab-B2-Gerbers.zip'))) as cam, \
             ZipFile(io.BytesIO(files.read('StepLab-B2-KiCad.zip'))) as cad:
            check(len(cam.namelist()) == 10, 'CAM file count')
            for name in cam.namelist():
                check(cam.read(name) == cad.read('Pocket/fab/' + name), name)
            pcb = cad.read('Pocket/Pocket.kicad_pcb')
            check(sha256(pcb).hexdigest() ==
                  '5b69dfbecc72e041dcbc22416ef17348735e2e18f6c7ddbbed4f949ea7114e92',
                  'supplied B2 PCB')
    print('PASS B2 archive, checksums, nested ZIPs, ten fabrication files and PCB')

if __name__ == '__main__':
    main()
