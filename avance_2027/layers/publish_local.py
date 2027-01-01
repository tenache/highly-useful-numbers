from pathlib import Path
import json,zipfile,runpy,re
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
if not __debug__: raise RuntimeError("Enable assertions")
with zipfile.ZipFile(ROOT/'Para-Thomas-2027-Millon.zip') as z:
    files={k:z.read(k) for k in z.namelist()}
data=json.loads((HERE/'scan_8000000.json').read_text())
audit=json.loads((HERE/'audit_8000000.json').read_text())
assert not audit['uncovered'] and audit['covered']==data['targets'] and data['failures']==0
assert data['guaranteed_digits']==61506596 and data['hcn']==10594415423
def fmt(x):return format(x,',').replace(',','.')
page=(HERE/'example.template.html').read_text(encoding="utf-8")
for mark,key in [('DIGITS','guaranteed_digits'),('TARGETS','targets'),('HCN','hcn'),('SUPPORT','K')]:
    page=page.replace('__'+mark+'__',fmt(data[key]))
assert not re.search('__\\w+__',page)
page=page.replace("Hasta dónde llegamos","La etapa de ocho millones de primos")
page=page.replace('<footer>','<footer><a href="Cambio.html">Continuar con el intercambio →</a>')
files['Capas.html']=page.encode()
K=max(k for k in (16000000,32000000,64000000) if (HERE/f'checked_{k}.json').exists())
current=json.loads((HERE/f'extension_{K}.json').read_text())['summary']
checked=json.loads((HERE/f'checked_{K}.json').read_text())
assert checked['through']==current['support']==K and checked['total']==current['hcn']
assert checked['independent_digits']>=current['digits'] and checked['blocks']==current['blocks']
chapter=(HERE/'trade.template.html').read_text(encoding='utf-8')
for mark,key in [('DIGITS','digits'),('HCN','hcn'),('SUPPORT','support')]:
    chapter=chapter.replace('__'+mark+'__',fmt(current[key]))
assert not re.search(r'__\w+__',chapter)
files['Cambio.html']=chapter.encode()
public=(HERE/'rebuild.template.html').read_text(encoding='utf-8').replace('__REBUILD__',(HERE/'rebuild.json').read_text()).encode()
files['HUN.html']=public
(HERE/'HUN.html').write_bytes(public)
demo=json.loads((HERE/'three.json').read_text())
from itertools import combinations
assert len(demo['masks'])==337 and len(demo['powers'])==24
wins=[s for s in combinations(range(24),3) if all(m&sum(1<<j for j in s) for m in demo['masks'])]
assert len(wins)==5 and (0,2,13) in wins and all(2 in s for s in wins)
files['Tres.html']=(HERE/'three.template.html').read_text(encoding='utf-8').replace('__DATA__',json.dumps(demo)).encode()
intro=files['Regalo-2027.html'].decode()
start=intro.index('<section>')
intro=intro[:start]+f"""<section><small>La última página del cuaderno</small>
<h2>Hasta {fmt(current['digits'])} cifras</h2>
<p>Thomas, seguí tus ramas un poco más. Conté {fmt(current['hcn'])} campeones y siguen siendo 107 los que baten tus dos récords. Todavía no sé si hay un último. En una de las ramas encontré un pequeño desafío para vos.</p>
<a style="display:inline-block;background:#ffd39b;color:#092927;border-radius:28px;padding:.8rem 1.2rem;text-decoration:none" href="Tres.html">¿Podés apagar las 337 luces? →</a>
<p><a href="HUN.html">¿Cuánto se puede borrar de un número? · El reloj exacto →</a></p>
<p><a href="Cambio.html">Dos primos por uno →</a></p>
<p><a href="Capas.html">La pista anterior · ¿Qué le falta al 180?</a></p>
</section>
"""+intro[start:]
intro=intro.replace("He seguido tus números hasta el millón de cifras.","En la primera búsqueda llegué al millón de cifras.")
files['Regalo-2027.html']=intro.encode()
files['00-LEEME.txt']=(f"""Para Thomas · Año Nuevo 2027

Abre Regalo-2027.html. «¿Podés apagar las 337 luces?» usa una capa real de la búsqueda.
El cálculo cubre al menos {fmt(current['digits'])} cifras. Todavía no sabemos si los dobles récords se acaban.
Los datos y las pruebas más recientes están en avance_2027/layers/.
Empezá por CHECKPOINT.md y LOCAL.md. FAREY.md documenta la nueva cota de tamaño.
Para comprobar las pruebas formales desde hunlean usa
lake env lean ../avance_2027/layers/LayerExchange.lean

Las páginas y las instrucciones siguientes documentan el recorrido anterior.

"""+files['00-LEEME.txt'].decode()).encode()
for name in ['RESULTS.md','README.md','SEPARATION.md','LayerExchange.lean','support.py','scan.py','fast.py',
             'verify.py','contrast.py','batch.py','scan_8000000.json','audit_8000000.json','support_8000000.npz',
             'cert_8000000.npz','verify_8000000.log']:
    files['avance_2027/layers/'+name]=(HERE/name).read_bytes()
files['avance_2027/TIP_LCM.md']=(HERE.parent/'TIP_LCM.md').read_bytes()
files['avance_2027/tip_lcm.py']=(HERE.parent/'tip_lcm.py').read_bytes()
for name in ['PACKETS.md','FAREY.md','LOCAL.md','CHECKPOINT.md','packet.py','uniform.py','farey.py',
             'window.py','ranges.py','ranges_check.py','islands.py','islands_check.py','chain.py','sale.py',
             'fine.py','cover_degree.py','cover_degree.json','fine.json','triple_check.py','three.json',
             'PAIR.md','radius.py','radius_edge.py','radius_max.py','radius_max.json','simple.py',
             'rebuild.py','rebuild_compare.py','rebuild.json','REBUILD.md','edge_audit.py',
             'reverse.py','reverse_check.txt',
             'replay.py','residual.py','extension.py','extension_check.py','uniform_128.json',
             'ranges_800_24.txt','ranges_800_24.json','chain_ranges_800_24_40_w-5.npz',
             'chain_ranges_800_24_40_w-5_sale.json','chain_ranges_800_24_40_w-5_residual.json',
             f'extension_{K}.json',f'checked_{K}.json']:
    files['avance_2027/layers/'+name]=(HERE/name).read_bytes()
for name,body in files.items():
    if name.endswith('.html'):
        for link in re.findall(r'href="([^"]+)"',body.decode()):
            assert link.startswith('#') or link in files,link
dest=HERE/'Thomas-2027.zip'
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
    for name,value in sorted(files.items()): z.writestr(name,value)
with zipfile.ZipFile(dest) as z:
    assert z.testzip() is None and all(z.read(k)==v for k,v in files.items())
print(len(files),'checked files')
runpy.run_path(str(HERE/'offline.py'))
