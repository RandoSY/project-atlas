"""Cross-package the two targets from pre-staged runtimes (see BUILD.md).

Run with CPython 3.12 and PyInstaller 6.22.3. This file is a build tool.
It is never imported during analysis or included in the executable.
"""
from pathlib import Path
import tarfile
from PyInstaller.archive.writers import CArchiveWriter, ZlibArchiveWriter

source = Path(__file__).resolve().parent
out = source.parent
base = out.parent
app = ['main.py','bench.py','desktop.py','explorer.py','ias.py','ias_mcp.py',
       'lab.py','metrics.json','dashboard.tpl','console.tpl']


def dependencies(folder):
    # Keep distribution metadata, license texts, schema files and timezone data.
    # Skip host bytecode, build tools and unrelated Windows development utilities.
    omit = set('bin PyInstaller _pyinstaller_hooks_contrib setuptools win32 win32com '
               'win32comext pythonwin pywin32_system32 adodbapi isapi win32ctypes '
               'PyWin32.chm ordlookup'.split())
    for f in sorted(folder.rglob('*')):
        name = f.relative_to(folder)
        if f.is_file() and '__pycache__' not in name.parts and name.parts[0] not in omit:
            yield str(name), f


def windows():
    win = base/'win'
    files = {name:source/name for name in app}
    files.update(dict(dependencies(win/'modules')))
    for f in win.iterdir():
        if f.suffix in ('.pyd','.dll') or f.name=='LICENSE.txt':
            files[f.name] = f
    for part in ('win32/win32api.pyd','win32/win32job.pyd','win32/lib/win32con.py',
                 'win32/lib/pywintypes.py','pywin32_system32/pywintypes312.dll'):
        files[Path(part).name] = win/'modules'/part
    # Use the official Windows standard library, including its bytecode.
    # The bootloader looks for it under the special name base_library.zip.
    files['base_library.zip'] = win/'python312.zip'
    entries = [(k.replace('/',chr(92)),str(v),True,'x') for k,v in files.items()]
    # The modules are ordinary extracted files, so no extra frozen imports
    # are needed in the PYZ table. Only the small entry script is compiled.
    ZlibArchiveWriter('empty.pyz',[])
    entries += [('PYZ.pyz','empty.pyz',False,'z'),
                ('bootstrap',str(source/'bootstrap.py'),True,'s')]
    CArchiveWriter('ias.pkg',entries,'python312.dll')
    loader = win/'modules/PyInstaller/bootloader/Windows-64bit-intel/run.exe'
    (out/'Windows/ias.exe').write_bytes(loader.read_bytes()+Path('ias.pkg').read_bytes())


def pi():
    root = base/'pi/root'
    # A tiny shell launcher avoids a second installer on Raspberry Pi OS.
    # This payload uses the operating system's standard shared libraries.
    header = (source/'pi-launch.sh').read_bytes()
    header = header.replace(b'@LINE@',str(header.count(b'\n')+1).encode())
    target = out/'Pi/ias'
    with target.open('wb') as stream:
        stream.write(header)
        with tarfile.open(fileobj=stream,mode='w:gz',compresslevel=5) as tar:
            def clean(info):
                if '__pycache__' in info.name or info.name.endswith('/sitecustomize.py'):
                    return None
                return info
            for path in ('usr/bin/python3.11','usr/lib/python3.11'):
                tar.add(root/path,path,filter=clean)
            tar.add(root/'usr/share/doc/python3.11-minimal/copyright','PYTHON-LICENSE')
            for name, f in dependencies(base/'pi/modules'):
                tar.add(f,'modules/'+name)
            for name in app:
                tar.add(source/name,'app/'+name)
    target.chmod(0o755)


if __name__ == '__main__':
    windows()
    pi()
