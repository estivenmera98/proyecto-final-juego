# Proyecto Final Juego · El Ahorcado

Proyecto de Lógica de Programación. El jugador elige la dificultad e intenta descubrir una palabra al azar antes de agotar sus vidas. El dibujo avanza con cada error y el juego guarda la mejor racha de cada nivel.

**Fecha de entrega** · 13 de diciembre de 2026

## Integrantes

- [Estiven Mera (@estivenmera98)](https://github.com/estivenmera98)
- [@wilixs102](https://github.com/wilixs102)

## Objetivo del sistema

Crear un juego de escritorio en Python que permita adivinar palabras en español, practicar vocabulario y comparar el progreso entre niveles. El proyecto aplica validación de entradas, manejo del estado de una partida y almacenamiento local.

## Cómo abrir la ventana

En Windows, haz doble clic en `Abrir-Ahorcado.cmd`. La ventana usa Tkinter, que viene con la instalación habitual de Python 3 para Windows. También puedes abrirla desde la carpeta del juego con `python interfaz.py` o `py -3 interfaz.py`.

Haz clic en las letras o escríbelas con el teclado. El dibujo muestra una parte nueva por cada fallo. El botón **Nueva partida** te permite volver a empezar.

| Nivel | Vidas | Pistas por partida |
| --- | --- | --- |
| Fácil | 6 | 1 |
| Normal | 5 | 1 |
| Experto | 4 | 0 |

- La categoría te orienta para descubrir una de 24 palabras de animales, frutas, instrumentos, naturaleza, tecnología y espacio.
- **Revelar una letra** muestra una letra pendiente en todas sus posiciones y conserva tus vidas.
- La **racha** cuenta las victorias seguidas en el mismo nivel. Si pierdes, cambias de nivel o abandonas una partida, la racha vuelve a cero.
- El **récord** guarda la mejor racha de cada nivel en SQLite y se conserva al cerrar la ventana. En Windows, la base se guarda en `%LOCALAPPDATA%\JuegoDelAhorcado\records.sqlite3`.

## Cómo jugar en la terminal

Abre una terminal en la carpeta que contiene `main.py` y ejecuta:

```powershell
python -m pip install -r requirements.txt
python main.py
```

Si en Windows usas el lanzador de Python, sustituye `python` por `py -3` en ambos comandos. Con Colorama instalada, también puedes ejecutar `.\Abrir-Ahorcado.cmd --consola`.

## Qué hace Colorama

Colorama facilita el uso de colores en la terminal de Windows. El juego usa verde para los aciertos y la victoria, amarillo para las entradas inválidas o repetidas y rojo para los fallos y la derrota.

En `main.py`, `just_fix_windows_console()` habilita la compatibilidad con los colores en Windows. `Fore` permite elegir el color del texto y `Style.RESET_ALL` recupera el formato normal después de cada mensaje.

## Cómo jugar

Cada turno acepta una letra de la A a la Z o la Ñ, en mayúscula o minúscula. Las entradas inválidas y las letras repetidas conservan las vidas. Una letra ausente y nueva consume una vida. Al acertar, se revelan todas las apariciones de la letra. Al perder, se muestra la palabra secreta.

En la terminal, la partida empieza con seis vidas. Pulsa **Enter** después de cada letra. Cuando aparezca **Fin de juego**, escribe `s` para empezar otra partida o `n` para salir.

## Cómo está organizado

| Archivo | Responsabilidad |
| --- | --- |
| [interfaz.py](interfaz.py) | Muestra el juego en una ventana con Tkinter y recibe jugadas por clic o teclado. |
| [main.py](main.py) | Ejecuta el ciclo de turnos, dibuja el ahorcado y permite jugar otra vez. |
| [juego.py](juego.py) | Conserva el estado de la partida y valida cada jugada. |
| [palabras.py](palabras.py) | Contiene el banco de palabras. |
| [records.py](records.py) | Guarda y consulta el récord de racha de cada nivel con SQLite. |
| [requirements.txt](requirements.txt) | Indica qué versión de Colorama instalar. |

Los condicionales de `Partida.intentar()` distinguen una entrada inválida, una letra repetida, un acierto y un fallo. El bucle de `jugar_partida()` repite los turnos hasta la victoria o la derrota. El bucle de `main()` permite iniciar otra partida con seis vidas.

## Diagrama de funcionalidad

```mermaid
flowchart TD
    A["Abrir el juego y elegir dificultad"] --> B["Elegir palabra al azar y mostrar su categoría"]
    B --> C{"¿Qué hace el jugador?"}
    C -->|"Ingresa una letra"| D{"¿La letra es válida y nueva?"}
    C -->|"Usa la pista disponible"| F["Revelar todas las posiciones de una letra"]
    C -->|"Cambia de nivel o reinicia"| R["Poner la racha en cero si se abandona la ronda o cambia el nivel"]
    R --> B
    D -->|"No"| C
    D -->|"Sí"| E{"¿La letra está en la palabra?"}
    E -->|"Sí"| F
    E -->|"No"| G["Restar una vida y actualizar el dibujo"]
    F --> H{"¿Palabra completa?"}
    H -->|"Sí"| I["Victoria: sumar a la racha y actualizar el récord si se supera"]
    H -->|"No"| C
    G --> J{"¿Quedan vidas?"}
    J -->|"Sí"| C
    J -->|"No"| K["Derrota: revelar la palabra y volver la racha a cero"]
    I --> L["Esperar una nueva partida"]
    K --> L
    L --> B
```

En la ventana, la pista está disponible una vez por partida en Fácil y Normal. En Experto se debe jugar sin revelar letras.

## Diagrama de arquitectura

```mermaid
flowchart LR
    U["Jugador"] -->|"Clic o teclado"| GUI["interfaz.py · Tkinter"]
    U -->|"Entrada de texto"| CLI["main.py · Consola y Colorama"]
    GUI -->|"Procesar jugadas"| LOG["juego.py · Partida"]
    CLI -->|"Procesar jugadas"| LOG
    GUI -->|"Palabras y categorías"| BANCO["palabras.py · Banco de palabras"]
    CLI -->|"Palabras"| BANCO
    GUI -->|"Consultar o guardar la mejor racha"| REC["records.py · Persistencia"]
    REC --> DB[("SQLite · Récord por nivel")]
```

## Herramientas e impacto

Python implementa las reglas, Tkinter crea la ventana y SQLite conserva los récords en el equipo. Colorama añade color a la versión de consola. Git y GitHub permiten revisar los cambios y compartir el código con el equipo y el docente.

El juego muestra cómo una aplicación pequeña puede practicar ortografía y vocabulario fuera de clase. Los mensajes en texto complementan las señales de color, el juego admite teclado y clics, y las partidas funcionan sin conexión a Internet.

## Demostración en clase

1. Abre el juego en **Normal**. Pulsa `Z` para mostrar que el dibujo avanza y se descuenta una vida. Vuelve a pulsar `Z` con el teclado para mostrar cómo se detecta un intento repetido.
2. Usa **Revelar una letra** y muestra cómo el tablero descubre todas las apariciones de esa letra. Cambia a **Experto** para demostrar el límite de cuatro vidas y explica cuándo termina la partida.
3. Gana una ronda y vuelve a abrir el juego. Selecciona el mismo nivel y comprueba que el récord sigue visible. Explica cómo Tkinter muestra la partida, `Partida` aplica las reglas y SQLite guarda la mejor racha.
