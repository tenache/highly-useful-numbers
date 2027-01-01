# Regalo de Año Nuevo · 31 diciembre 2026 · Europe/Madrid

## Edición de un millón de cifras · 18:59, Madrid

El archivo para regalar es **Para-Thomas-Ano-Nuevo-2027.html**. Incluye
la tarjeta, las cinco páginas, siete documentos enlazados y el archivo
Para-Thomas-2027-Millon.zip dentro del propio HTML. Se puede guardar el
ZIP desde el botón superior. No hace falta instalar nada para verlo.
Las ediciones anteriores se conservan. Se mantiene la pausa de las tareas
programadas que carecían de acceso al proyecto. Sin publicación ni envíos.

* MILLION.md documenta el cálculo y sus límites. alternate.py y million.py
  generan la tabla intervals_1000000.npz sin leer listas previas. En el
  tramo de 100.000 cifras coincidieron todas las ramas con generate.py.
* cover.py verificó los mismos 107 dobles récords entre 95.080.218 HCN.
  audit_million.py comprobó los 115.080 certificados grandes por otra vía.
  En 95.080.094 casos basta cambiar el mayor primo. seventeen.tsv enumera
  las otras 17 derrotas, seis de ellas récords de h entre los HCN.
* lcm_bridge.py aplicó el criterio del prefijo de next_hun/night7/LEMMA_B.md.
  Los 243 casos que quedan incluyen 193 hasta 961 cifras y 50 a partir de
  962, con 47 récords de h entre esos 50. El último tiene 5.101 cifras.
  Los 89.850.776 HCN de 96.001 a 1.000.000 cifras cumplen n > 10^198 L_j.
  exceptions_1000000.tsv omite el 1 en ambos recuentos.
* hunlean/LcmTest.lean integra las demostraciones anteriores y las nuevas
  sobre lotes de primos, mínimos comunes múltiplos y sustituciones.
  lake env lean LcmTest.lean terminó correctamente. Los 22 informes de
  axiomas solo listaron propext, Classical.choice y Quot.sound.
  La enumeración en Python sigue fuera de Lean. La pregunta infinita sigue abierta.
* build_million.py crea el ZIP a partir de Para-Thomas-2027-Edicion.zip.
  standalone.py lo incrusta en el HTML único. Se repitieron cover.py,
  audit_million.py y lcm_bridge.py sobre una copia extraída. Los tres pasaron.
  node avance_2027/check_pages.cjs probó los 107 números y las 17 sustituciones.
  browser_check.py probó la navegación en el regalo íntegro con Chrome sin
  ventana, también con el marco de 390 píxeles. No se editó el trabajo simultáneo
  en next_hun/night7 ni en playground.

## Historial de las ediciones anteriores


Thomas investiga si hay finitos HUN. Su esposa quiere regalarle el mayor avance
posible antes de medianoche. Sin administrador, sin instalación ni publicación.
La edición para entregar es **Para-Thomas-2027-Edicion.zip**. Inicio-2027.html
es la tarjeta y Los-107.html el explorador. No alterar el original
Para-Thomas-2027.zip del que parte build.py. Los demás archivos de Thomas,
incluidos los no rastreados por git, deben conservarse. Las ampliaciones nuevas
están en avance_2027/ y hunlean/WholeStalk.lean. Actualiza este registro por sesión.

## Sesión inicial, aprox. 13:08

* Lee PROOF.md para el argumento finito y sus límites. Se ha pasado de verificar
  19.575 candidatos de una tabla asumida completa a contrastar su integridad con
  enteros. exact.py prueba por cálculo que no hay HCN omitidos bajo 10^96000
  (incluye 1 aparte). El principio nuevo para este proyecto es que F=n/rad(n)
  debe ser récord de T2(z)=∏(1+v_p(z)/2). Se reducen más de mil millones de
  pares a 53.353 patrones candidatos y 1.041.657 comparaciones de intervalos.
  Revisar de forma crítica el argumento y probar mejoras bienvenidas.
* small.py volvió a hallar 107 HUN en la primera parte sin usar la lista original
  y contrastó el resultado con data/run1/hnn.txt. El último tiene 961 cifras.
  blocks.py y verify_blocks.py descartan todos los 5.204.086 HCN de 962 hasta
  96.000 cifras mediante UNA regla fija por cada una de las 22.946 ramas.
  No hay una prueba general de finitud. tests.py reproduce hasta 20.000 y detecta
  un HCN borrado en memoria en un ensayo negativo.
* En hunlean, lake env lean WholeStalk.lean pasó con Lean v4.37.1 y sin avisos.
  Los once #print axioms dan solo propext, Classical.choice, Quot.sound. Es
  autocontenido con Mathlib. Las últimas adiciones son wholeStalk,
  oldGainPersists, extendBase, repeatRecord. Nunca importes juntos los ficheros
  de versiones anteriores pues definen nombres idénticos. No afirmar que Lean
  ha verificado los programas o la enumeración. Las notas previas del proyecto
  sobre F2 en next_hun/night7/STALK_COUNT.md son un borrador analítico separado.
* python -I -B avance_2027/build.py reconstruye la edición desde el ZIP previo,
  los scripts y resultados de esta carpeta, hunlean/WholeStalk.lean y
  catalogo.template.html. Añadir a la lista explícita de archivos de build.py
  si incorporas material nuevo. Los HTML principales se regeneran. La edición
  actual (28 archivos) se probó extrayéndola en directorio temporal y ejecutando
  desde allí los 5 programas de verificación con -I -B. Pasaron. Node comprobó la
  interacción en JS, no se ha probado el aspecto gráfico en un navegador.
* Los datos compactos stalks.npz están dentro de Para-Thomas-2027.zip. Los
  programas los leen directamente del ZIP original en este espacio de trabajo.
  En una copia entregable los leen de next_hun/night7/stalks.npz.
  Las ejecuciones usan un solo proceso. Para no mezclar hallazgos con conjeturas,
  verificar cualquier cambio antes de añadirlo. El ZIP se reemplaza de forma
  atómica al final de build.py. Hay tiempo hasta las 23:59 de Madrid.

## Ampliación hasta las 100.000 cifras, aprox. 13:15

Se ha hecho YA el generador por intervalos de puntuación propuesto más abajo.
Leer primero GENERATE.md y generate.py. Sin ninguna lista previa, usando
solo exact.py, small.py, generate.py y from_scratch.py con Python y NumPy, se
han vuelto a encontrar 107 HUN hasta 100.000 cifras. 5.450.101 HCN incluido
el 1. Se comprobó desde carpeta temporal vacía con solo esos cuatro ficheros.
La intersección con el proyecto hasta 96.000 coincide exactamente. Las 23.408
ramas desde las 962 cifras se descartan enteras, con uno o dos niveles.
El ZIP de 31 ficheros se regenera con build.py. Archivo raíz Inicio-2027.html.
Siete-ramas.html sigue explicando los resultados previos de 96.000 cifras.

Para la siguiente sesión, priorizar una revisión adversarial independiente
del generador y de la demostración. La elección de d solo requiere comparar
el primer G con el score suficiente, y recortar en ambos sentidos. Verificar
especialmente la poda, soportes de menor tamaño, los extremos truncados y
cómo se asegura el máximo de pérdidas. Hay mucho margen hasta las 23:30 para
dar prioridad a teoremas nuevos y a la conjetura de finitud sobre simplemente
subir el límite. El cálculo de 100.000 ya está entregable. Actualizar con
pruebas efectivas y no repetir tareas. Si se ensayan rangos superiores, el
tamiz y los límites en exact.py están pensados para 100.000 y no hay que
presentar un éxito sin comprobación exacta del alcance.

## Líneas que merece la pena explorar, según el avance de las sesiones

1. Revisión adversarial de exact.py, sobre todo de la poda, la cota B y la
   cobertura por intervalos. Un buen siguiente salto sería un verificador
   independiente que no comparta la estrategia de búsqueda. O deducir todos los
   intervalos de las ramas a partir de T2 sin lista de HCN previa.
2. En la vía infinita, hacer uso del **nuevo objeto de estudio**: no se necesita
   probar algo por cada HCN, basta en el nacimiento de cada familia T2 que
   llega a ser HCN. Estudiar el coste de sus competidores por bandas de score.
   Para cada par de patrones F,G el entero d=ceil(log2(T2(F)/T2(G))) es fijo.
   R_(r+d) G cuesta cada vez más frente a R_r F cuando d>0, y menos si d<0.
   Aunque el soporte no quepa en r+d, la puntuación sigue siendo una cota
   inferior. Las intersecciones de estos semiejes podrían dar un generador
   exacto de intervalos y una vía para demostrar que existe una rama ganadora
   suficientemente larga. No confundir la media F2 con la conjetura F3.
3. Demostrar piezas adicionales en Lean que tengan valor matemático propio.
   Examinar requisitos actuales de Palomar en fuentes primarias antes de
   preparar un borrador de presentación local. No completar ni inventar datos
   personales, aprobaciones de autores, licencia propia ni autoría. No enviar.
4. Si hay avances claros, incorporarlos al ZIP con verificación. Si no,
   conservar el mejor ZIP y explicar el obstáculo en este registro. La sesión
   de las 23:30 debe reservar tiempo para la entrega final y comprobar los enlaces.
   Escribir al usuario en español práctico, sin exagerar resultados. No programar
   nuevas automatizaciones: ya hay una serie acotada al 31 de diciembre.
