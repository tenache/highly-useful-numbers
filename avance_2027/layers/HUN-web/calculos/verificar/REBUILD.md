# ¿Cuánto se puede borrar de un número?

El ejemplo usa el HUN conocido número 107, de 961 cifras. Lo llamamos N.
La pregunta sobre la existencia de un último HUN sigue abierta. Los
resultados de la enumeración se refieren a esta lista y a sus límites.
No se afirma prioridad en la literatura.

## Un lema de reconstrucción

Sea M > 1 un campeón de la cantidad de divisores o HCN. Sea A una familia
finita de divisores de M que también son HCN. Definimos el mcm vacío como 1.
Escribimos los primos de M en orden creciente con sus exponentes. Son los
primeros primos, con exponentes no crecientes. De lo contrario se obtiene
un entero menor con igual cantidad de divisores intercambiando exponentes.

Al final de cada bloque de exponentes iguales, anotamos el último primo
elevado a ese exponente. Llamemos E al conjunto de potencias anotadas.
El mcm de A es M si y solo si cada potencia de E divide a algún miembro
de A. La necesidad se sigue de que el mcm toma el máximo de cada exponente.
Para la suficiencia, un HCN que alcanza la última potencia de un bloque
alcanza todas las anteriores de ese bloque por la monotonía de exponentes.

Por eso, si A reconstruye M, el número mínimo de eliminaciones necesarias
para impedirlo es el mínimo, entre las potencias de E, de sus frecuencias
en A. Hay que eliminar todos los testigos de alguna potencia y esto basta.
Cuando el mínimo es único hay un único conjunto mínimo de eliminaciones.

## El caso de 961 cifras

Tomamos los 25.208 divisores campeones propios de N. Los ocho extremos
de bloque y sus frecuencias son los siguientes.

| Potencia | Frecuencia |
|---|---:|
| 2^17 | 66 |
| 3^10 | 2.651 |
| 5^6 | 10.452 |
| 7^5 | 7.524 |
| 11^4 | 6.741 |
| 23^3 | 3.188 |
| 89^2 | 915 |
| 2137 | 88 |

Luego se pueden eliminar 65 elementos arbitrarios. Eliminar exactamente
los 66 múltiplos de 2^17 deja mcm N/2, comprobado con enteros. Cada divisor
se representa por una máscara de ocho bits. Hay 78 máscaras observadas.
Dos divisores reconstruyen N si su unión cubre los ocho bits.
El recuento da 9.978 parejas no ordenadas entre 317.709.028 posibles.
Una comprobación independiente usa la equivalencia

    mcm(a,b) = N   ⇔   mcd(N/a,N/b) = 1    para a|N y b|N.

Basta recorrer las parejas en que al menos un elemento contiene 2137.
Toda pareja válida está entre ellas. La verificación elimina duplicados.

Para una selección uniforme de k elementos distintos, sea b(S) la
cantidad de divisores que no contienen ninguna potencia de S, para S
subconjunto de E. Por inclusión y exclusión, la probabilidad exacta es

    [Σ_S (−1)^|S| C(b(S),k)] / C(25208,k).

Es no decreciente porque se puede tomar una permutación uniforme e ir
agregando elementos. La probabilidad pasa de 49,976797 % a 50,101124 %
al pasar de 401 a 402 elementos, con porcentajes redondeados.

## Una pregunta que se puede intentar refutar

Sea M > 1 un HCN. Si el mcm de todos sus divisores propios que son HCN
es M, ¿existen dos de ellos cuyo mcm ya sea M? En los 25.341 HCN mayores
que 1 hasta N, incluyendo N, hay 23.223 casos con pareja y 2.118 en que
ni siquiera la familia completa alcanza. Entre los 106 HUN mayores que
1 de la lista, las cantidades son 99 y 7. Estas cifras son evidencia
finita. No se conoce aquí una prueba general.

Una condición suficiente sencilla para tener pareja, cuando la familia
completa reconstruye M, es que M/p sea HCN para algún primo p divisor de M.
Entre los divisores de la familia hay alguno que conserva toda la potencia
de p de M. Junto con M/p alcanza el mcm buscado.

## Relojes

Una tasa racional reducida a/b de eventos por segundo se representa sin
fracciones de marca en una escala de T marcas por segundo si y solo si
a divide a T. El intervalo es T b/a. El doble récord de N equivale a dos
récords de compatibilidad para tasas enteras, entre escalas de hasta N
marcas. No implica una ventaja de velocidad, almacenamiento ni coste.

La unidad [flick](https://github.com/facebookarchive/Flicks) tiene
1/705600000 de segundo. Los HUN 71 a 107 admiten esta unidad y los
anteriores no. El ejemplo de redondeo es deliberadamente elemental.
Una implementación práctica puede usar el mcm de las tasas necesarias
o fracciones exactas. No se afirma que un producto haya adoptado N.

## Reproducción

Los dos programas de esta carpeta se ejecutan con Python 3 y NumPy.
El primero parte del entero de 961 cifras de la lista double_records.tsv
y regenera todos los HCN hasta él con generate.py y exact.py. El listado
de HUN se toma como dato para la comparación de los 107. El segundo
programa reconstruye los HCN y comprueba la pregunta de las parejas
mediante conjuntos de bits. Para cada candidato prueba los posibles
primeros divisores que aportan la potencia más rara. Para encontrar al
segundo intersecta los conjuntos de divisores que aportan lo que falta.

    python -I -B rebuild.py
    python -I -B rebuild_compare.py

En rebuild.json, ends contiene las parejas [primo, exponente]. El bit
menos significativo corresponde al primer extremo. classes contiene
[mascara, frecuencia], stats contiene [posición HUN, cantidad de divisores
campeones propios, mínimo de las frecuencias, cantidad de parejas].
scores contiene [tamaño de la muestra, porcentaje redondeado].
