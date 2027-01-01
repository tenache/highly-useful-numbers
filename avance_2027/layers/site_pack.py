"""Package the stand-alone public page and just the modules needed for the example."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
here=Path(__file__).resolve().parent
items={'index.html':(here/'HUN.html').read_bytes(),
       'calculos/double_records.tsv':(here.parent/'double_records.tsv').read_bytes()}
for name in ['rebuild.py','rebuild_compare.py','rebuild.json','REBUILD.md']:
    items['calculos/verificar/'+name]=(here/name).read_bytes()
for name,marker in [('exact.py','def table():'),('generate.py','def compare(stalks):')]:
    src=(here.parent/name).read_text(encoding='utf-8')
    assert marker in src
    content=src.split(marker)[0].split('"""',2)[-1].lstrip()
    items['calculos/'+name]=content.encode()
items['LEEME.txt']="""Abrí index.html en un navegador. La página funciona sola y sin conexión.
Para incorporarla a un sitio alcanza con ese archivo. El enlace a la
documentación original de los flicks requiere conexión.

Los datos, el argumento matemático y las instrucciones para repetir
los cálculos están en calculos/verificar/REBUILD.md.
""".encode()
path=here/'HUN-web.zip'
with ZipFile(path,'w',ZIP_DEFLATED) as z:
    for key,body in items.items():
        assert b'Thomas' not in body and b'Regalo' not in body
        z.writestr(key,body)
with ZipFile(path) as z:
    assert z.testzip() is None
    for name in z.namelist():
        if name.endswith('.py'): compile(z.read(name),name,'exec')
print(path.name,path.stat().st_size)
