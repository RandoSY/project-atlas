"""Build the two independent host engines, compare all square replies and fail on mismatch."""
from pathlib import Path
import subprocess as sp
import tempfile
import os
os.chdir(Path(__file__).resolve().parents[1])
with tempfile.TemporaryDirectory() as folder:
    traces=[]
    for name, command in [
        ('current', ['gcc','-std=c11','-Wall','-Wextra','-Werror','-Isrc','tests/test.c','src/root.c','src/heading.c','-lm']),
        ('reference', ['g++','-std=c++17','tests/reference.cpp'])]:
        exe=Path(folder)/(name+'.exe')
        sp.run(command+['-o',str(exe)],check=True)
        output=sp.check_output([str(exe)],text=True)
        print(name,output,sep='\n')
        traces.append([line for line in output.splitlines() if line.startswith('ID ')])
    if len(traces[0])!=8 or traces[0]!=traces[1]:
        raise SystemExit('FAIL square traces differ')
    print('PASS 8/8 replies match reference for command, ID, X, Y and heading.')
