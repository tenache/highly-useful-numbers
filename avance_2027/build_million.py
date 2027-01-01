"""Assemble the million-digit edition locally from the previous archive."""
from pathlib import Path
from tempfile import NamedTemporaryFile
import os,json,zipfile,re,importlib.util
import numpy as np
from math import prod
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
if not __debug__: raise RuntimeError("Enable assertions (no -O).")

def mini():
    spec=importlib.util.spec_from_file_location('alternate',HERE/'alternate.py')
    alt=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(alt)
    examples=[]
    for s in (HERE/'seventeen.tsv').read_text(encoding="ascii").splitlines()[1:]:
        *small,n=s.split()
        examples.append([*map(int,small),n])
    assert len(examples)==17
    N=int(examples[-1][-1])
    P=alt.primes_up_to(4000)
    K=alt.crossing(P,N)
    R=[1]
    for p in P[:K]: R.append(R[-1]*p)
    runs=[]
    nums=[1]
    with np.load(HERE/'intervals_1000000.npz',allow_pickle=False) as data:
        rows=data['rows']
    for row in rows:
        a,b=map(int,row[:2])
        if a>K: continue
        F=prod(R[x] for x in row[2:])
        r=a
        while r<=b and r<=K and R[r]*F<=N:
            nums.append(R[r]*F)
            r+=1
        if a<r: runs.append([a,r-1,str(F)])
    nums.sort()
    assert len(nums)==len(set(nums))==6052
    for i,d,p,h,best,q,u,win,record,s in examples:
        n=int(s)
        assert nums[i]==n and len(s)==d and n%p==n%q==0
        assert h==sum(n%x==0 for x in nums)
        assert win==sum((n//q*u)%x==0 for x in nums)
        assert win>=h>best
    page=(HERE/'millon.template.html').read_text(encoding="utf-8")
    for marker,part in [('__CASES__',examples),('__PRIMES__',P[:K]),('__RUNS__',runs)]:
        assert page.count(marker)==1
        page=page.replace(marker,json.dumps(part,separators=(',',':')))
    return page

def build():
    with zipfile.ZipFile(ROOT/'Para-Thomas-2027-Edicion.zip') as archive:
        files={f:archive.read(f) for f in archive.namelist()}
    for f in ['million.py','cover.py','alternate.py','audit_million.py','lcm_bridge.py',
              'intervals_1000000.npz','witness_1000000.txt','exceptions_1000000.tsv',
              'seventeen.tsv','MILLION.md']:
        files['avance_2027/'+f]=(HERE/f).read_bytes()
    for f in ['hunlean/LcmTest.lean','next_hun/night7/LEMMA_A.md','next_hun/night7/LEMMA_B.md',
              'next_hun/night7/FAMILIES.md']:
        files[f]=(ROOT/f).read_bytes()
    proof=files['hunlean/LcmTest.lean'].decode()
    assert proof.count('#print axioms')==22 and 'sorry' not in proof
    for f in ['small.py','generate.py','from_scratch.py','exact.py','double_records.tsv']:
        assert files['avance_2027/'+f]==(HERE/f).read_bytes()
    def update(page):
        return (page.replace('Inicio-2027.html','Regalo-2027.html')
            .replace('Los-107.html','Los-107-Millon.html')
            .replace('hunlean/WholeStalk.lean','hunlean/LcmTest.lean')
            .replace('avance_2027/GENERATE.md','avance_2027/MILLION.md')
            .replace('las 100.000 cifras','el millón de cifras')
            .replace('las 100.000','el millón de cifras')
            .replace('de 100.000 cifras','de un millón de cifras'))
    intro=update(files.pop('Inicio-2027.html').decode())
    intro=intro.replace('He querido guardar aquí cada uno de tus 107 números para que puedas recorrerlos, desde el 1 hasta el de 961 cifras. También hay un programa para reconstruir la lista desde cero hasta el millón de cifras.',
        'He seguido tus números hasta el millón de cifras. Encontré los mismos 107 dobles récords, desde el 1 hasta el de 961 cifras. Te los he guardado todos.')
    anchor='<section><small>Para tus cuadernos</small>'
    assert anchor in intro
    intro=intro.replace(anchor,"""<section><small>Un reto para estrenar el año</small>
<h2>El secreto del 47</h2>
<p>Encontré un número de 289 cifras que se resistía a este truco. Probé las 618 maneras de sustituir su último primo y ninguna bastó. Entonces miré un poco más atrás en la rama.</p>
<p>Te dejo ese número y otras dieciséis sorpresas. A ver si encuentras el empate.</p>
<a style="display:inline-block;background:#ffd39b;color:#092927;border-radius:28px;padding:.8rem 1.2rem;text-decoration:none" href="Millon.html">Probar el cambio →</a>
</section>
"""+anchor)
    visual=update(files.pop('Los-107.html').decode())
    visual=visual.replace('5.424.745','95.054.862').replace('23.408','115.080')
    visual=visual.replace('En la rama 20679 de la tabla original','En la rama 112888 de la nueva tabla').replace('como máximo 40','como máximo 88').replace('al menos 842','al menos 4.252').replace('1.196 candidatos','4.319 candidatos')
    visual=visual.replace('<footer>','<footer><a href="Millon.html">Explorar las diecisiete sorpresas →</a><br>')
    assert all(x in visual for x in ['95.054.862','115.080','4.319 candidatos','4.252'])
    pages={'Regalo-2027.html':intro,'Los-107-Millon.html':visual,'Millon.html':mini()}
    for key,page in pages.items():
        assert '100.000' not in page and 'Inicio-2027' not in page
        files[key]=page.encode()
    old=files['Siete-ramas.md'].decode()
    files['Siete-ramas.md']=update(old).encode()
    files['00-LEEME.txt']="""Para Thomas · Año Nuevo 2027

Extrae el ZIP en una carpeta y abre Regalo-2027.html con el navegador.
Todo el regalo se puede leer y explorar sin conexión y sin instalar nada.

Millon.html te propone un reto con 17 números. Los-107-Millon.html reúne
los 107 dobles récords. El último que encontramos tiene 961 cifras.
Se han examinado los enteros positivos hasta un millón de cifras.
La pregunta de si hay un último doble récord sigue abierta.

El argumento, el alcance exacto y los pasos para reproducir los cálculos
están en avance_2027/MILLION.md. Los programas usan Python y NumPy.
Las notas de diciembre sobre el mínimo común múltiplo están en
next_hun/night7. Hacen referencia a otros ficheros del proyecto original.
La comprobación nueva funciona sin esos ficheros.

La versión conjunta de las pruebas generales es hunlean/LcmTest.lean.
Se comprobó con Lean y Mathlib 4.37.1. Los otros archivos Lean documentan
etapas previas y comparten definiciones. Se verifican por separado.
La enumeración numérica se hizo en Python y queda fuera de Lean.

A partir del proyecto de Thomas y de sus notas de diciembre, con ayuda de
OpenAI Codex. No se ha publicado ni enviado a Palomar.
""".encode()
    for key,data in files.items():
        if key.endswith('.html'):
            for ref in re.findall(r'href="([^"]+)"',data.decode()):
                if not ref.startswith('#'): assert ref in files,(key,ref)
    out=ROOT/'Para-Thomas-2027-Millon.zip'
    with NamedTemporaryFile(dir=HERE,suffix='.zip',delete=False) as tmp:
        with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
            for name in sorted(files): z.writestr(name,files[name])
    with zipfile.ZipFile(tmp.name) as z:
        assert z.testzip() is None and all(z.read(k)==v for k,v in files.items())
    os.replace(tmp.name,out)
    for name in pages: (ROOT/name).write_bytes(files[name])
    print(out.name,len(files),'files',out.stat().st_size,'bytes')
if __name__=='__main__': build()
