"""Build the edition from the untouched 2027 archive. Run in the workspace."""
from pathlib import Path
import json, zipfile, re, csv, os
from tempfile import NamedTemporaryFile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
if not __debug__: raise RuntimeError("Enable assertions (no -O).")
def build():
    with zipfile.ZipFile(ROOT/'Para-Thomas-2027.zip') as archive:
        files={f:archive.read(f) for f in archive.namelist()}
    with (HERE/'double_records.tsv').open(encoding='utf-8') as fp:
        records=[[int(r['digits']),int(r['h']),r['n']] for r in csv.DictReader(fp,delimiter='\t')]
    assert len(records)==107
    assert all(len(n)==d and n.isdigit() for d,h,n in records)
    assert all(int(x[2])<int(y[2]) and x[1]<y[1] for x,y in zip(records,records[1:]))
    assert [sum(a<=d<=b for d,h,n in records) for a,b in [(1,101),(224,298),(866,961)]]==[70,25,12]
    visual=(HERE/'catalogo.template.html').read_text(encoding='utf-8')
    visual=visual.replace('__RECORDS__',json.dumps(records,separators=(',',':')))
    intro=files.pop('Feliz-2027.html').decode('utf-8')
    insert="""<section><small>Tus números, uno a uno</small>
<h2>Un año nuevo y 107 dobles récords</h2>
<p>He querido guardar aquí cada uno de tus 107 números para que puedas recorrerlos, desde el 1 hasta el de 961 cifras. También hay un programa para reconstruir la lista desde cero hasta las 100.000 cifras.</p>
<a style="display:inline-block;background:#ffd39b;border-radius:28px;color:#092927;padding:.8rem 1.2rem;text-decoration:none" href="Los-107.html">Explorar los 107 números →</a>
</section>
"""
    anchor='<section><small>Un empate en catorce casillas</small>'
    assert anchor in intro
    intro=intro.replace(anchor,insert+anchor)
    intro=intro.replace('hunlean/Thomas2027.lean','hunlean/WholeStalk.lean').replace('Siete-ramas.md','avance_2027/GENERATE.md')
    files['Inicio-2027.html']=intro.encode('utf-8')
    files['Los-107.html']=visual.encode('utf-8')
    for f in ['blocks.py','verify_blocks.py','blocks.jsonl','small.py','early_cases.jsonl','double_records.tsv','exact.py','tests.py','PROOF.md','GENERATE.md','generate.py','from_scratch.py']:
        files['avance_2027/'+f]=(HERE/f).read_bytes()
    files['hunlean/WholeStalk.lean']=(ROOT/'hunlean/WholeStalk.lean').read_bytes()
    # Retain earlier versions for provenance, with explicit version-specific notes.
    files['Siete-ramas.md']=files['Siete-ramas.md'].replace(b'Open Feliz-2027.html',b'Open Inicio-2027.html')
    files['Siete-ramas.md']=('Edición ampliada. El estudio y la verificación más recientes se encuentran en avance_2027/GENERATE.md y hunlean/WholeStalk.lean. Lo que sigue documenta las versiones anteriores.\n\n'+files['Siete-ramas.md'].decode()).encode()
    files['00-LEEME.txt']="""Para Thomas · Año Nuevo 2027

Extrae primero el contenido del ZIP y abre Inicio-2027.html.
Para recorrer todos los números abre Los-107.html. Las páginas funcionan sin conexión.

El cálculo llega hasta 100.000 cifras. El último doble récord que encontramos tiene
961 cifras. La pregunta sobre si hay infinitos sigue abierta.

El argumento matemático y las instrucciones de comprobación están en
avance_2027/GENERATE.md. El cálculo se puede repetir con Python y NumPy ejecutando\npython -I -B avance_2027/from_scratch.py\nLa tabla está en avance_2027/double_records.tsv.
Para verificar la versión más reciente de las pruebas generales en Lean,
usa hunlean/WholeStalk.lean en un proyecto con Mathlib 4.37.1. Las versiones
anteriores se comprueban por separado, ya que comparten definiciones.

El trabajo parte del proyecto de Thomas y se amplió con ayuda de OpenAI Codex.
No se ha publicado ni enviado a Palomar.
""".encode()
    for name,b in files.items():
        if name.endswith('.html'):
            for ref in re.findall(r'href="([^"]+)"',b.decode()):
                if not ref.startswith('#'): assert ref in files,ref
    for page in ['Inicio-2027.html','Los-107.html']:
        (ROOT/page).write_bytes(files[page])
    out=ROOT/'Para-Thomas-2027-Edicion.zip'
    with NamedTemporaryFile(dir=HERE,suffix='.zip',delete=False) as tmp:
        with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
            for name in sorted(files): z.writestr(name,files[name])
    with zipfile.ZipFile(tmp.name) as z:
        assert z.testzip() is None and all(z.read(k)==v for k,v in files.items())
    os.replace(tmp.name,out)
    print(out.name,len(files),'files',out.stat().st_size,'bytes')
if __name__=='__main__': build()
