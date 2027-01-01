# Los HUN, de los relojes a las cadenas de divisibilidad

**Elegí tres HUN conocidos, los que quieras. Siempre hay uno que divide exactamente a otro.** Funciona incluso si elegís números de cientos de cifras. La explicación cabe en dos listas de posiciones.

Esta guía distingue las propiedades **demostradas** para cualquier HUN de los **patrones comprobados** en los 107 conocidos. Una regularidad en la lista podría fallar si apareciera otro HUN. Las aplicaciones son modelos que se pueden usar y probar. No se presupone que los HUN se hayan elegido históricamente por su doble récord.

## Para empezar

Un **campeón de divisores** o **HCN** es un entero positivo que tiene más divisores que cualquier entero positivo menor. Si además tiene más *divisores que son campeones* que cualquier entero positivo menor, es un **HUN**, un número altamente útil. Para el segundo récord también compiten los enteros que no son campeones.

Contamos el 1 y, cuando corresponde, el propio número. Escribimos τ(n) para el número de divisores y h(n) para la cantidad de divisores campeones.

| Número | τ(n) | Divisores campeones | h(n) | ¿Es HUN? |
|---:|---:|---|---:|:---:|
| 24 | 8 | 1, 2, 4, 6, 12, 24 | 6 | Sí |
| 48 | 10 | 1, 2, 4, 6, 12, 24, 48 | 7 | Sí |
| 60 | 12 | 1, 2, 4, 6, 12, 60 | 6 | No |
| 120 | 16 | 1, 2, 4, 6, 12, 24, 60, 120 | 8 | Sí |

El 60 es un buen ejemplo para explicar la diferencia. Tiene más divisores que el 48, pero contiene menos campeones. Incluso el 24 lo empata en el segundo recuento.

## Cinco propiedades demostradas

### 1. Los dos récords se pueden combinar

Todo HUN supera a cualquier entero positivo menor con una puntuación del tipo **a × τ(n) + b × h(n)**, con pesos no negativos y al menos uno positivo. Cada rival más chico pierde en las dos columnas, así que cambiar la importancia relativa de las columnas nunca cambia el ganador.

### 2. Los primos aparecen en orden y sin huecos

Todo HUN mayor que 1 empieza por el 2 y usa primos consecutivos. Los exponentes nunca aumentan al pasar a un primo mayor. Esto se cumple para todos los HCN.

Por ejemplo, 360 = 2³ × 3² × 5. Si un primo mayor tuviera más copias que uno menor, intercambiar sus exponentes daría un número más chico con la misma cantidad de divisores. Un primo ausente tiene exponente cero, así que el argumento también explica por qué no puede haber huecos.

### 3. Se pueden dibujar y contar por encaje

Dibujá una fila por primo y una casilla por copia. El 24 cabe dentro del 360. El 48 sobresale una casilla en la primera fila.

```text
Primo      360       24        48
  2        ■■■       ■■■       ■■■■
  3        ■■        ■         ■
  5        ■
```

Un número divide a otro exactamente cuando su dibujo cabe en el otro, fila por fila. Así, h(n) cuenta cuántos dibujos de campeones caben en el de n. En matemáticas, estos dibujos de filas decrecientes se llaman *diagramas de Young*.

### 4. Todo cambio que abarata un HUN pierde más campeones de los que gana

Pasar de 120 a 48 equivale a quitar un 5 y poner un 2. Desaparecen dos campeones de la lista de divisores, el 60 y el 120. Entra uno, el 48. Los demás son comunes a las dos listas.

La regla vale para **cualquier** entero positivo menor. Si se tachan los divisores campeones comunes a las dos listas, en la del HUN siempre quedan más. Esta es una forma de buscar rivales sin tener que volver a contarlo todo.

### 5. Para reconstruir un campeón basta mirar el final de cada grupo

Supongamos que queremos recuperar M como mínimo común múltiplo, o mcm, de varios campeones que lo dividen. Agrupemos los primos de M que tienen el mismo exponente. Basta comprobar que entre los divisores elegidos esté cubierta la última potencia de cada grupo.

Por ejemplo, 720 = 2⁴ × 3² × 5. Hay que cubrir 16, 9 y 5. El 48 aporta 16 y el 180 aporta 9 y 5. Juntos recuperan el 720.

En 5.040 = 2⁴ × 3² × 5 × 7, el 5 y el 7 están en el mismo grupo. Basta exigir el 7 porque todo campeón divisible por 7 ya contiene un 5. La propiedad 2 prueba la misma regla para grupos de cualquier tamaño.

Esto permite medir la **resistencia a las pérdidas**. Si la lista completa reconstruye M, contá cuántos elementos aportan cada potencia necesaria. La menor de esas frecuencias es la cantidad mínima de elementos que hay que borrar para impedir la reconstrucción. Hay que borrar todos los que aportan alguna de las potencias, y con eso alcanza.

## Ocho hallazgos en los 107 HUN conocidos

La posición 1 corresponde al 1. La posición 2 corresponde al 2. Todas las posiciones se refieren a la [lista ordenada de los 107 HUN](../double_records.tsv).

### 6. Dos cadenas alcanzan para ordenarlos todos

Separá las siguientes **19 posiciones** en una lista y dejá las otras 88 en otra. Conservá el orden original dentro de cada una.

```text
6, 8, 12, 16, 17, 18, 23, 26, 29, 31, 33, 34, 37, 39, 40, 63, 65, 80, 82
```

En **cada lista, cada número divide al siguiente**. Si elegís tres HUN, dos caen en la misma lista y el menor divide al mayor. Una sola lista sería imposible, porque 48 no divide a 120. En términos matemáticos, el conjunto conocido tiene anchura exactamente 2 bajo divisibilidad.

### 7. Para sincronizar cualquier selección alcanzan dos de sus miembros

Elegí tantos HUN conocidos como quieras. Para hallar su mcm basta conservar el mayor elegido de cada cadena que tenga algún elegido. Los demás ya dividen a esos. Para el máximo común divisor, o mcd, vale la regla inversa. Conservá el menor de cada cadena.

Por ejemplo, entre 24, 48, 120 y 360, los dos que determinan el mcm son 48 y 360. El resultado es 720. Esta propiedad se deduce de las dos cadenas, sin revisar cada selección posible.

### 8. Solo 44 parejas se resisten a la división exacta

Hay 5.671 parejas distintas. En 5.627 el menor divide al mayor. Para las 44 restantes, preguntamos por cuánto hay que multiplicar al mayor para que el menor lo divida. Si los números son a < b, ese factor mínimo es a / mcd(a,b).

| Factor mínimo | Parejas |
|---:|---:|
| 2 | 37 |
| 3 | 1 |
| 4 | 2 |
| 7 | 1 |
| 43 | 3 |

En todos los casos basta añadir copias de **un solo primo**. Por ejemplo, 48 no divide a 120, pero sí a 240.

### 9. El 43 y el 3.612 responden a dos preguntas diferentes

Si elegís un HUN y querés que admita como divisores a **todos los anteriores**, en 83 posiciones ya los admite. En las otras 24 basta multiplicarlo por 2, 3, 4, 7 o 43. El peor caso exige 43 y ocurre en las posiciones 81 y 83.

Si querés elegir **un único multiplicador de antemano**, que funcione para cualquier posición, el menor es 3.612. Es el mcm de los cinco factores de la tabla. El 43 resuelve el peor caso individual, pero no es múltiplo de 2, por ejemplo.

### 10. Cerrar la lista bajo mcd y mcm solo añade 14 números

Formá todos los mcd y mcm entre miembros de la lista. Aparecen cuatro números nuevos como mcd y diez como mcm. Al repetir las dos operaciones con los **121 números** resultantes, ya no aparece ninguno más. Es un pequeño retículo distributivo de enteros.

Un ejemplo es mcm(10.080, 15.120) = 30.240. Ambos números de partida son HUN y el resultado no lo es.

### 11. El siguiente HUN suele costar un solo primo

De los 106 saltos entre HUN consecutivos, 76 consisten en multiplicar por un primo. En 13 se multiplica por un entero compuesto. En los otros 17, el siguiente HUN no es múltiplo del anterior. El salto de 240 a 360, por ejemplo, cambia un 2 por un 3.

### 12. Hay siete excepciones a la reconstrucción

De los 106 HUN mayores que 1, hay 99 que se pueden recuperar como mcm de sus divisores campeones propios, es decir, sin usar el número buscado. En los 99 alcanza alguna pareja. En estos siete no alcanza ni siquiera la lista completa.

**2, 4, 24, 48, 10.080, 17.297.280 y 48.519.593.772.249.600.**

El 24 explica bien el obstáculo. Entre 1, 2, 4, 6 y 12, ninguno aporta el 8. El mcm de los cinco se queda en 12.

### 13. El más resistente ocupa la posición 98

Si aplicamos la regla de la propiedad 5 a los HUN conocidos mayores que 1, el más resistente tiene **918 cifras**. Entre sus 23.945 divisores campeones propios podés borrar 126 cualesquiera y todavía se recupera. Hay una elección de 127 que lo impide.

El tamaño por sí solo no predice esa resistencia. El de 961 cifras tolera 65 borrados arbitrarios.

## Cuatro maneras de usarlos

### 14. Un reloj con muchas velocidades exactas

Un reloj de T marcas por segundo admite una tasa de d pulsos por segundo sin redondear si d divide a T. Con 120 marcas entran exactamente 24, 30, 40 y 60 pulsos por segundo. Con 100 marcas no entra ninguna de esas cuatro tasas.

Un HUN como T maximiza simultáneamente la cantidad de tasas enteras admitidas y la cantidad de tasas que a su vez son campeonas, frente a cualquier T menor.

Si las tasas ya están fijadas, suele convenir su mcm. Para 44.100 y 48.000 muestras por segundo alcanza con 7.056.000 marcas. Como curiosidad, los HUN de las posiciones 71 a 107 admiten exactamente el [flick](https://github.com/facebookarchive/Flicks), una unidad de 1/705.600.000 de segundo concebida para audio y vídeo.

### 15. Un tablero que se pueda reorganizar

Con 24 fichas se pueden formar rectángulos de 1 × 24, 2 × 12, 3 × 8 y 4 × 6, sin sobrantes. En general, si distinguimos filas de columnas, hay exactamente τ(n) disposiciones de n fichas. De ellas, h(n) tienen un número de columnas que también es campeón. Esto sirve para diseñar actividades de reparto donde interesa poder volver a subdividir cada fila.

### 16. Un sorteo con cantidades variables de participantes

Numerá 120 resultados equiprobables del 0 al 119. Para repartir el premio entre d participantes, usá el resto de dividir el resultado por d. Con 8 participantes cada uno recibe 15 resultados posibles. Con 12 recibe 10. Con 7 el reparto ya no es uniforme.

Un HUN maximiza cuántos tamaños de grupo permiten este reparto exacto y cuántos de esos tamaños son campeones. La uniformidad presupone que los resultados originales son equiprobables.

### 17. Casos de prueba para programas de fracciones

Los grandes caben en programas que manejan enteros de precisión arbitraria. Se puede elegir un HUN como denominador común, sumar fracciones cuyos denominadores lo dividan y comparar el resultado con una implementación independiente. También se puede elegir un denominador que no lo divida para comprobar que el programa detecte el resto.

Es una aplicación concreta para probar conversiones de tiempo, simplificación de fracciones y cálculos de mcm. El atractivo está en tener muchas divisiones exactas dentro del mismo ejemplo. La eficiencia para una tarea particular hay que medirla.

## Tres preguntas para un matemático

1. **¿Pueden existir tres HUN tales que ninguno divida a otro?** Un solo trío así rompería el patrón de las dos cadenas.
2. **Si a y b son HUN y a < b, ¿es a / mcd(a,b) siempre 1 o una potencia de un único primo?** Los 107 conocidos cumplen esta condición. Los valores concretos de la tabla podrían cambiar.
3. **Si un HCN mayor que 1 se puede reconstruir mediante el mcm de sus divisores campeones propios, ¿siempre alcanza una pareja?** Hasta el mayor HUN conocido se comprobaron 25.341 HCN mayores que 1. En 23.223 alcanzó una pareja y en 2.118 ni siquiera alcanzó la familia completa.

Son preguntas sugeridas por los cálculos. No se afirma que sean inéditas ni que carezcan de respuesta en la literatura.

## Cómo comprobar los patrones

Este bloque usa únicamente Python 3 y la tabla del proyecto. Se ejecuta desde la carpeta que contiene este documento. Comprueba las cadenas, los factores de compatibilidad y el cierre bajo mcd y mcm.

```python
from collections import Counter
from itertools import combinations
from math import gcd, lcm
from pathlib import Path

filas = Path("../double_records.tsv").read_text().splitlines()[1:]
H = [int(f.split()[-1]) for f in filas]
assert len(H) == 107 and H == sorted(set(H))
posiciones = {6, 8, 12, 16, 17, 18, 23, 26, 29, 31, 33, 34, 37, 39, 40, 63, 65, 80, 82}
for lado in (True, False):
    cadena = [n for i, n in enumerate(H, 1) if (i in posiciones) == lado]
    assert all(b % a == 0 for a, b in zip(cadena, cadena[1:]))

factores = Counter(a // gcd(a, b) for a, b in combinations(H, 2))
assert factores == {1: 5627, 2: 37, 3: 1, 4: 2, 7: 1, 43: 3}
assert lcm(*factores) == 3612
historial = [lcm(*H[:i]) // n for i, n in enumerate(H, 1)]
assert Counter(historial) == {1: 83, 2: 18, 3: 1, 4: 2, 7: 1, 43: 2}
assert [i for i, f in enumerate(historial, 1) if f == 43] == [81, 83]

G = {gcd(a, b) for a, b in combinations(H, 2)}
L = {lcm(a, b) for a, b in combinations(H, 2)}
U = set(H) | G | L
assert (len(G - set(H)), len(L - set(H)), len(U)) == (4, 10, 121)
assert all(gcd(a, b) in U and lcm(a, b) in U for a, b in combinations(U, 2))
```

Los cálculos de reconstrucción se detallan en [REBUILD.md](REBUILD.md), con los [datos por posición](rebuild.json) y los programas [rebuild.py](rebuild.py) y [rebuild_compare.py](rebuild_compare.py). Para explorar los saltos entre posiciones también está el [análisis de cadenas del proyecto](../../what_if/mine/chain.py).
