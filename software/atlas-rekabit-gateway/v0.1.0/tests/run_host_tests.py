import pathlib, subprocess, tempfile
root=pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    out=pathlib.Path(tmp)/'protocol_test'
    subprocess.run(['g++','-std=c++11','-Wall','-Wextra','-Werror','-I',str(root/'lib/AtlasRekaBit/src'),str(root/'tests/protocol_test.cpp'),'-o',str(out)],check=True)
    subprocess.run([str(out)],check=True)
with tempfile.TemporaryDirectory() as tmp:
    out=pathlib.Path(tmp)/'root_packet_test'
    subprocess.run(['g++','-std=c++11','-Wall','-Wextra','-Werror','-I',str(root/'lib/AtlasRekaBit/src'),str(root/'tests/root_packet_test.cpp'),'-o',str(out)],check=True)
    subprocess.run([str(out)],check=True)
