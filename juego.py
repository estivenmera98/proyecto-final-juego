from string import ascii_uppercase


LETRAS_VALIDAS = ascii_uppercase + "Ñ"
VIDAS_INICIALES = 6


class Partida:
    def __init__(self, palabra, vidas_iniciales=VIDAS_INICIALES):
        if vidas_iniciales < 1:
            raise ValueError("La partida debe comenzar con al menos una vida.")
        self.palabra = palabra
        self.vidas_iniciales = vidas_iniciales
        self.vidas = vidas_iniciales
        self.aciertos = set()
        self.fallos = set()

    @property
    def tablero(self):
        # Una letra acertada se muestra en todas las posiciones donde aparece.
        return " ".join(
            letra if letra in self.aciertos else "_" for letra in self.palabra
        )

    @property
    def ganada(self):
        return all(letra in self.aciertos for letra in self.palabra)

    @property
    def terminada(self):
        return self.ganada or self.vidas == 0

    def intentar(self, entrada):
        if self.terminada:
            raise ValueError("La partida ya terminó.")

        letra = entrada.strip().upper()
        # Se valida antes de registrar el intento o descontar vidas.
        if len(letra) != 1 or letra not in LETRAS_VALIDAS:
            return "invalida"
        if letra in self.aciertos or letra in self.fallos:
            return "repetida"
        if letra in self.palabra:
            self.aciertos.add(letra)
            return "acierto"

        self.fallos.add(letra)
        self.vidas -= 1
        return "fallo"
