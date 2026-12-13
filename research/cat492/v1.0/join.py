from pathlib import Path
import hashlib, zipfile
d=Path(__file__).parent
out=d/'ATLAS-CAT492-surfaces.zip'
data=b''.join((d/(out.name+'.part0'+k)).read_bytes() for k in '01')
assert hashlib.sha256(data).hexdigest()=='cf0f826734977f1cfafbca1c5f0c079fe6aed27ea95820d425d95560a70337a5'
out.write_bytes(data)
assert zipfile.ZipFile(out).testzip() is None
print(out)
