"""One command for the local data archive. No network or installation."""
from pathlib import Path
import subprocess,sys,json,importlib.util
from fractions import Fraction
if not __debug__: raise RuntimeError('Assertions required')
here=Path(__file__).resolve().parent
def run(*args):
    print('Checking',*args,flush=True)
    subprocess.run([sys.executable,'-I','-B',*args],cwd=here,check=True)
run('islands_check.py','islands_400_1000.bin','--check-only')
run('triple_check.py','--check-only')
run('extension.py','--large','--check-only')
run('extension_check.py','64000000','--check-only')
run('radius_edge.py')
spec=importlib.util.spec_from_file_location('radius',here/'radius.py')
radius=importlib.util.module_from_spec(spec)
spec.loader.exec_module(radius)
data=json.loads((here/'radius_max.json').read_text())
assert data['best']==[17868841,26736,4227]
radius.check(data['blocks'],Fraction(8912,1409))
print('OK. Las comprobaciones de la ampliación y los ejemplos coinciden con los archivos guardados.')
