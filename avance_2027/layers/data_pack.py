"""Create a separate local archive with the saved streams and the full project."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib
here=Path(__file__).resolve().parent
if not __debug__: raise RuntimeError('Assertions required')
files=['islands_400_1000.npz','islands_400_1000.bin','recheck.py']
for x in [8000000,16000000,32000000,48000000]:
    files.extend([f'islands_400_{x-9999}.bin',f'islands_525_{x-9}.bin'])
target=here/'Thomas-2027-Datos.zip'
with ZipFile(here/'Thomas-2027.zip') as project,ZipFile(target,'w',ZIP_DEFLATED,compresslevel=3) as z:
    for key in project.namelist(): z.writestr(key,project.read(key))
    for f in files: z.write(here/f,'avance_2027/layers/'+f)
    z.writestr('01-VERIFICAR.txt',"""Thomas · Archivos de cálculo

Esta edición incluye las tablas completas de las dos particiones.
La tarjeta se abre con Regalo-2027.html. Para ver los ejemplos no hace falta Python.

Si querés comprobar la ampliación con las tablas guardadas, extraé el ZIP y,
desde la carpeta que contiene este texto, ejecutá con Python 3 y NumPy

python -I -B avance_2027/layers/recheck.py

El programa comprueba la coincidencia entre tablas de 1.000 a 8 millones,
el ejemplo de los 337 campeones, las dos particiones y los certificados de
8 a 64 millones, y la prueba de las parejas frecuentes. Puede tardar varios
minutos y consumir varios GB de memoria. No modifica las tablas.

La comprobación usa los registros almacenados. Para regenerarlos desde
los primos, o verificar el recorrido anterior, leé CHECKPOINT.md y README.md
dentro de avance_2027/layers. La demostración sobre el infinito sigue abierta.
""".encode())
with ZipFile(target) as z:
    assert z.testzip() is None
    for f in files: assert z.read('avance_2027/layers/'+f)==(here/f).read_bytes()
print(target.name,target.stat().st_size,hashlib.sha256(target.read_bytes()).hexdigest())
