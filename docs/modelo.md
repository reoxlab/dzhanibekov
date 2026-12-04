# Modelo de giro libre

En el sistema del cuerpo se toma una terna principal dextrógira con momentos de inercia `I₁ = 0,51 < I₂ = 0,67 < I₃ = 1,18`. Los tres valores se expresan en una misma unidad arbitraria de inercia. La T representa la orientación del cuerpo. Sus dimensiones aparentes se eligen para la proyección y sus componentes carecen de una distribución de masa asignada.

Con torque externo nulo se integran las ecuaciones de Euler

```text
I₁ dω₁/dt = (I₂ − I₃) ω₂ ω₃
I₂ dω₂/dt = (I₃ − I₁) ω₃ ω₁
I₃ dω₃/dt = (I₁ − I₂) ω₁ ω₂
```

donde `ωᵢ` es la componente de la velocidad angular sobre el eje principal `i` en rad/s, `Iᵢ` es su momento de inercia y `t` es el tiempo en segundos. El mango se alinea con el segundo eje. Se fija la condición inicial `ω(0) = 2π (0,03, 1,19, −0,03) rad/s`, donde el factor `2π` convierte las tres entradas de vueltas/s a rad/s.

La orientación se obtiene mediante

```text
dq/dt = ½ q ⊗ (0, ω)
```

donde `q` representa la rotación activa del cuerpo al espacio, `⊗` indica el producto de Hamilton y `(0, ω)` es el cuaternión puro de velocidad angular en el sistema del cuerpo. Se usa la identidad como orientación inicial. Simulado con Python mediante `solve_ivp`, con DOP853 y tolerancias absoluta y relativa iguales a `10⁻¹⁰`.

## Validación y comparación

Se comparan los invariantes de referencia `|Iω|` y `½ Σᵢ Iᵢωᵢ²`, donde `I` es el tensor diagonal de inercia y la suma abarca los tres ejes. Sobre 26 001 instantes se obtienen derivas relativas máximas de `2,18 × 10⁻¹⁰` y `4,36 × 10⁻¹⁰`, respectivamente. También se transforma el vector `Iω` al espacio con el cuaternión. La norma de la diferencia respecto al vector inicial, dividida entre su módulo inicial, alcanza como máximo `2,25 × 10⁻⁹`.

Se cuenta un vuelco por cada cruce de `ω₂` por cero. En los 26 s simulados se obtienen los tiempos 1,362, 4,367, 7,372, 10,376, 13,381, 16,386, 19,391, 22,395 y 25,400 s. El intervalo medio entre cruces es de 3,004771 s. Se mide `ω₂ ≈ ±1,19038` vueltas/s, mientras que `ω₁` alcanza extremos de aproximadamente `±1,19038` vueltas/s y `ω₃` varía de `−0,43922` a `−0,02789` vueltas/s. Los picos de la tercera componente tienen signo negativo con el signo elegido para la perturbación inicial.

La ventana de la gráfica abarca 14 s y se desplaza al avanzar la escena de 26 s. La escala vertical es simétrica para que se vea el giro de ambos signos. El intervalo y los extremos anteriores corresponden a la simulación. Las curvas de referencia de @physmagic se describen en la especificación del proyecto.

La observación de la tuerca en 1985 se documenta en el trabajo de Trivailo y Kojima (1). La misión Soyuz T‑13 a la Saliut 7 se documenta en Portree (2).

1. [Trivailo y Kojima, *Enhancement of the attitude dynamics capabilities of the spinning spacecraft using inertial morphing*](https://www.cambridge.org/core/journals/aeronautical-journal/article/enhancement-of-the-attitude-dynamics-capabilities-of-the-spinning-spacecraft-using-inertial-morphing/3FE9E0A25F69D9409EC627AF690F5D1E).
2. [Portree, *Mir Hardware Heritage*, NASA](https://www.nasa.gov/wp-content/uploads/static/history/SP-4225/documentation/mhh/mirhh-part1.pdf).
