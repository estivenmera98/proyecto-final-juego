import sys
from random import choice

from colorama import Fore, Style, just_fix_windows_console

from juego import Partida, VIDAS_INICIALES
from palabras import PALABRAS


MENSAJES = {
    "invalida": "Ingresa una sola letra de la A a la Z o la Ñ.",
    "repetida": "Ya probaste esa letra. Conservas tus vidas.",
    "acierto": "¡Acertaste!",
    "fallo": "Esa letra no está en la palabra. Pierdes una vida.",
}

COLORES = {
    "invalida": Fore.YELLOW,
    "repetida": Fore.YELLOW,
    "acierto": Fore.GREEN,
    "fallo": Fore.RED,
}


def mostrar_mensaje(texto, color):
    if sys.stdout.isatty():
        texto = f"{color}{texto}{Style.RESET_ALL}"
    print(texto)


def dibujar_ahorcado(errores):
    # Cada error agrega una pieza. El orden corresponde a las seis vidas.
    cabeza = "O" if errores >= 1 else " "
    tronco = "|" if errores >= 2 else " "
    brazo_izq = "/" if errores >= 3 else " "
    brazo_der = "\\" if errores >= 4 else " "
    pierna_izq = "/" if errores >= 5 else " "
    pierna_der = "\\" if errores >= 6 else " "
    return "\n".join((
        " +---+",
        " |   |",
        f" {cabeza}   |",
        f"{brazo_izq}{tronco}{brazo_der}  |",
        f"{pierna_izq} {pierna_der}  |",
        "     |",
        "=======",
    ))


def mostrar_estado(partida):
    print()
    print(dibujar_ahorcado(VIDAS_INICIALES - partida.vidas))
    print(f"Palabra: {partida.tablero}")
    print(f"Vidas restantes: {partida.vidas}")
    print(f"Letras fallidas: {', '.join(sorted(partida.fallos)) or 'ninguna'}")


def jugar_partida(palabra):
    partida = Partida(palabra)
    print("\n=== Inicio de juego ===")
    print(f"Adivina la palabra. Tienes {partida.vidas} vidas.")

    # El turno se repite hasta descubrir la palabra o agotar las vidas.
    while not partida.terminada:
        mostrar_estado(partida)
        resultado = partida.intentar(input("Ingresa una letra: "))
        mostrar_mensaje(MENSAJES[resultado], COLORES[resultado])

    mostrar_estado(partida)
    if partida.ganada:
        mostrar_mensaje("¡Ganaste!", Fore.GREEN)
    else:
        mostrar_mensaje(f"Perdiste. La palabra era {partida.palabra}.", Fore.RED)
    print("=== Fin de juego ===")


def quiere_repetir():
    while True:
        respuesta = input("¿Quieres jugar de nuevo? (s/n): ").strip().lower()
        if respuesta in ("s", "n"):
            return respuesta == "s"
        print("Responde con s o n.")


def main():
    just_fix_windows_console()
    print("Juego del Ahorcado")
    try:
        while True:
            jugar_partida(choice(PALABRAS))
            if not quiere_repetir():
                print("Gracias por jugar.")
                break
    except (EOFError, KeyboardInterrupt):
        print("\nJuego interrumpido.")


if __name__ == "__main__":
    main()
