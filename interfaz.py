import sqlite3
import tkinter as tk
from random import choice

from juego import LETRAS_VALIDAS, Partida, VIDAS_INICIALES
from palabras import CATEGORIAS, PALABRAS
from records import RUTA_RECORDS, cargar_records, guardar_record


FONDO = "#101621"
PANEL = "#182231"
TECLA = "#25344A"
BORDE = "#354762"
TEXTO = "#F2F6FF"
SUAVE = "#ABBBD0"
MENTA = "#70E8BC"
ROJO = "#FF8992"
AMARILLO = "#FFCB80"
FUENTE = "Segoe UI"

FILAS = ("QWERTYUIOP", "ASDFGHJKLÑ", "ZXCVBNM")
NIVELES = {
    "Fácil": (VIDAS_INICIALES, True),
    "Normal": (5, True),
    "Experto": (4, False),
}
MENSAJES = {
    "acierto": ("¡Bien! Esa letra está en la palabra.", MENTA),
    "fallo": ("Esa letra no aparece. Pierdes una vida.", ROJO),
    "repetida": ("Ya usaste esa letra. Prueba otra.", AMARILLO),
}


class Ahorcado(tk.Frame):
    def __init__(self, ventana, ruta_records=RUTA_RECORDS):
        super().__init__(ventana, bg=FONDO, padx=26, pady=22)
        self.pack(fill="both", expand=True)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        self.partida = None
        self.racha = 0
        self.nivel = "Normal"
        self.nivel_elegido = tk.StringVar(value=self.nivel)
        self.ruta_records = ruta_records
        try:
            self.records = cargar_records(ruta_records)
        except (OSError, sqlite3.Error):
            self.records = {}

        cabecera = tk.Frame(self, bg=FONDO)
        cabecera.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        tk.Label(cabecera, text="El Ahorcado", bg=FONDO, fg=TEXTO,
                 font=(FUENTE, 30, "bold")).pack(side="left")
        self.reiniciar = tk.Button(
            cabecera, text="Nueva partida", command=self.nueva_partida,
            bg=MENTA, fg=FONDO, activebackground="#A5F6D8",
            activeforeground=FONDO, relief="flat", cursor="hand2",
            font=(FUENTE, 11, "bold"), padx=16, pady=7,
            highlightbackground=FONDO, highlightcolor=TEXTO,
            highlightthickness=2,
        )
        self.reiniciar.pack(side="right")
        self.marcador = tk.Label(cabecera, bg=FONDO, fg=SUAVE, font=(FUENTE, 11, "bold"))
        self.marcador.pack(side="right", padx=16)

        contenido = tk.Frame(self, bg=FONDO)
        contenido.grid(row=1, column=0, sticky="nsew")
        contenido.columnconfigure(1, weight=1)
        contenido.rowconfigure(0, weight=1)

        dibujo = tk.Frame(contenido, bg=PANEL, padx=20, pady=18)
        dibujo.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        tk.Label(dibujo, text="Dificultad", bg=PANEL, fg=SUAVE,
                 font=(FUENTE, 10, "bold")).pack(anchor="w")
        selector = tk.Frame(dibujo, bg=PANEL)
        selector.pack(fill="x", pady=(3, 14))
        for nivel in NIVELES:
            tk.Radiobutton(
                selector, text=nivel, value=nivel, variable=self.nivel_elegido,
                command=self.cambiar_nivel, indicatoron=False, relief="flat",
                bg=TECLA, fg=TEXTO, selectcolor=BORDE, activebackground=BORDE,
                activeforeground=TEXTO, cursor="hand2", font=(FUENTE, 10, "bold"),
                highlightbackground=PANEL, highlightcolor=MENTA, highlightthickness=2,
                pady=4,
            ).pack(side="left", fill="x", expand=True)
        self.vidas = tk.Label(dibujo, bg=PANEL, fg=TEXTO, font=(FUENTE, 14, "bold"))
        self.vidas.pack(anchor="w")
        self.indicador = tk.Canvas(dibujo, width=258, height=8, bg=PANEL, highlightthickness=0)
        self.indicador.pack(anchor="w", pady=(9, 4))
        self.dibujo = tk.Canvas(dibujo, width=258, height=310, bg=PANEL, highlightthickness=0)
        self.dibujo.pack(fill="both", expand=True)

        juego = tk.Frame(contenido, bg=PANEL, padx=20, pady=18)
        juego.grid(row=0, column=1, sticky="nsew")
        tk.Label(juego, text="Palabra secreta", bg=PANEL, fg=TEXTO,
                 font=(FUENTE, 14, "bold")).pack(anchor="w")
        self.categoria = tk.Label(juego, bg=PANEL, fg=AMARILLO, font=(FUENTE, 10))
        self.categoria.pack(anchor="w", pady=(3, 0))
        self.tablero = tk.Canvas(juego, height=71, bg=PANEL, highlightthickness=0)
        self.tablero.pack(fill="x", pady=8)
        self.estado = tk.Label(juego, bg=PANEL, fg=SUAVE, font=(FUENTE, 11, "bold"), anchor="w")
        self.estado.pack(fill="x", pady=(0, 18))
        controles = tk.Frame(juego, bg=PANEL)
        controles.pack(fill="x", pady=(0, 9))
        tk.Label(controles, text="Elige una letra o usa tu teclado.",
                 bg=PANEL, fg=SUAVE, font=(FUENTE, 10)).pack(side="left")
        self.pista = tk.Button(
            controles, command=self.usar_pista, bg=TECLA, fg=AMARILLO,
            activebackground=BORDE, activeforeground=AMARILLO, disabledforeground=SUAVE,
            relief="flat", cursor="hand2", font=(FUENTE, 10, "bold"), padx=10, pady=3,
            highlightbackground=PANEL, highlightcolor=AMARILLO, highlightthickness=2,
        )
        self.pista.pack(side="right")
        self.teclas = {}
        for fila in FILAS:
            linea = tk.Frame(juego, bg=PANEL)
            linea.pack(pady=3)
            for letra in fila:
                boton = tk.Button(
                    linea, text=letra, width=3, height=1,
                    command=lambda letra=letra: self.intentar(letra),
                    bg=TECLA, fg=TEXTO, activebackground=BORDE,
                    activeforeground=TEXTO, relief="flat", cursor="hand2",
                    font=(FUENTE, 11, "bold"), pady=7, padx=0,
                    highlightbackground=PANEL, highlightcolor=MENTA,
                    highlightthickness=2,
                )
                boton.pack(side="left", padx=2)
                self.teclas[letra] = boton

        self.nueva_partida()
        self.tablero.bind("<Configure>", self.dibujar_tablero)
        self.dibujo.bind("<Configure>", self.dibujar_ahorcado)
        ventana.bind("<KeyPress>", self.pulsar_tecla)

    def nueva_partida(self):
        anterior = self.partida.palabra if self.partida else None
        if self.partida and not self.partida.terminada:
            self.racha = 0
        palabra = choice([candidata for candidata in PALABRAS if candidata != anterior])
        self.partida = Partida(palabra, NIVELES[self.nivel][0])
        self.pista_usada = False
        self.categoria.configure(text=f"Categoría · {CATEGORIAS[palabra]}")
        self.estado.configure(text="Elige una letra para empezar.", fg=SUAVE)
        self.actualizar()

    def cambiar_nivel(self):
        seleccionado = self.nivel_elegido.get()
        if seleccionado == self.nivel:
            return
        self.nivel = seleccionado
        self.racha = 0
        self.nueva_partida()

    def pulsar_tecla(self, evento):
        letra = evento.char.upper()
        if len(letra) == 1 and letra in LETRAS_VALIDAS:
            self.intentar(letra)

    def usar_pista(self):
        if not NIVELES[self.nivel][1] or self.pista_usada or self.partida.terminada:
            return
        pendientes = sorted(set(self.partida.palabra) - self.partida.aciertos)
        self.pista_usada = True
        self.intentar(choice(pendientes), con_pista=True)

    def intentar(self, letra, *, con_pista=False):
        if self.partida.terminada:
            return

        resultado = self.partida.intentar(letra)
        if self.partida.ganada:
            self.racha += 1
            mensaje, color = "¡Ganaste! Descubriste la palabra.", MENTA
            if self.racha > self.records.get(self.nivel, 0):
                try:
                    record = guardar_record(self.ruta_records, self.nivel, self.racha)
                    self.records[self.nivel] = record
                    if record == self.racha:
                        mensaje = "¡Ganaste! Nuevo récord de racha."
                except (OSError, sqlite3.Error):
                    self.records[self.nivel] = self.racha
                    mensaje = "¡Ganaste! Récord disponible durante esta sesión."
        elif self.partida.terminada:
            self.racha = 0
            mensaje, color = f"Perdiste. La palabra era {self.partida.palabra}.", ROJO
        elif con_pista:
            mensaje, color = f"La pista reveló la letra {letra}.", AMARILLO
        else:
            mensaje, color = MENSAJES[resultado]
        self.estado.configure(text=mensaje, fg=color)
        self.actualizar()

    def actualizar(self):
        record = self.records.get(self.nivel, 0)
        self.marcador.configure(text=f"Racha  {self.racha}     Récord  {record}")
        pista_permitida = NIVELES[self.nivel][1]
        pista_disponible = pista_permitida and not self.pista_usada and not self.partida.terminada
        texto_pista = "Pista usada" if self.pista_usada else "Revelar una letra"
        self.pista.configure(
            text=texto_pista if pista_permitida else "Sin pista",
            state="normal" if pista_disponible else "disabled",
        )
        total_vidas = self.partida.vidas_iniciales
        self.vidas.configure(text=f"Vidas  {self.partida.vidas} / {total_vidas}")
        self.indicador.delete("all")
        paso = 264 / total_vidas
        for indice in range(total_vidas):
            x = indice * paso
            color = MENTA if indice < self.partida.vidas else TECLA
            self.indicador.create_rectangle(x, 0, x + paso - 6, 8, fill=color, outline="")

        for letra, boton in self.teclas.items():
            if letra in self.partida.aciertos:
                fondo, texto = "#254943", MENTA
            elif letra in self.partida.fallos:
                fondo, texto = "#543443", ROJO
            else:
                fondo, texto = TECLA, TEXTO
            usada = letra in self.partida.aciertos or letra in self.partida.fallos
            boton.configure(
                bg=fondo, fg=texto, disabledforeground=texto if usada else SUAVE,
                state="disabled" if usada or self.partida.terminada else "normal",
            )
        self.dibujar_tablero()
        self.dibujar_ahorcado()

    def dibujar_tablero(self, evento=None):
        lienzo = self.tablero
        lienzo.delete("all")
        letras = self.partida.tablero.split()
        ancho = evento.width if evento else lienzo.winfo_width()
        if ancho <= 1:
            return
        paso = min(51, (ancho - 2) / len(letras))
        inicio = (ancho - paso * len(letras)) / 2
        for indice, letra in enumerate(letras):
            secreta = letra == "_"
            color = BORDE if secreta else MENTA
            if secreta and self.partida.terminada:
                letra, color = self.partida.palabra[indice], ROJO
            x = inicio + indice * paso
            lienzo.create_rectangle(x + 3, 7, x + paso - 3, 62,
                                    fill=FONDO, outline=color, width=1)
            if letra != "_":
                lienzo.create_text(x + paso / 2, 34, text=letra, fill=color,
                                   font=(FUENTE, 18, "bold"))

    def dibujar_ahorcado(self, evento=None):
        lienzo = self.dibujo
        lienzo.delete("all")
        alto = evento.height if evento else lienzo.winfo_height()
        desplazamiento = max(0, (alto - 310) / 2)

        def linea(x1, y1, x2, y2, color, ancho):
            lienzo.create_line(x1, y1 + desplazamiento, x2, y2 + desplazamiento,
                               fill=color, width=ancho, capstyle="round")

        for y in range(25, 300, 20):
            for x in range(8, 251, 20):
                lienzo.create_oval(x, y + desplazamiento, x + 2, y + desplazamiento + 2,
                                   fill=BORDE, outline="")

        for segmento in ((35, 280, 224, 280), (63, 279, 63, 47),
                         (63, 47, 174, 47), (63, 95, 111, 47), (174, 47, 174, 88)):
            linea(*segmento, SUAVE, 5)

        partes = round(6 * len(self.partida.fallos) / self.partida.vidas_iniciales)
        if partes >= 1:
            lienzo.create_oval(151, 88 + desplazamiento, 197, 134 + desplazamiento,
                               outline=ROJO, width=5)
        cuerpo = ((174, 134, 174, 197), (173, 149, 143, 176), (175, 149, 205, 176),
                  (174, 195, 149, 234), (174, 195, 199, 234))
        for segmento in cuerpo[:max(0, partes - 1)]:
            linea(*segmento, ROJO, 5)


def main():
    ventana = tk.Tk()
    ventana.title("El Ahorcado")
    ventana.geometry("980x660")
    ventana.minsize(875, 580)
    ventana.configure(bg=FONDO)
    Ahorcado(ventana)
    ventana.mainloop()


if __name__ == "__main__":
    main()
