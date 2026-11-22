
import tkinter as tk
from tkinter import ttk, messagebox
import time
import random


class SimuladorNTN:

    def __init__(self, ventana):

        self.ventana = ventana
        self.ventana.title(
            "Conectividad satelital NTN y LEO: Starlink y Direct-to-Cell (2026)"
        )
        self.ventana.geometry("1250x900")
        self.ventana.minsize(1050, 760)
        self.ventana.configure(bg="#EEF2F7")

        # VARIABLES
        self.tecnologia = tk.StringVar(value="starlink")
        self.mensaje = tk.StringVar()
        self.estado = tk.StringVar(
            value="Esperando transmisión..."
        )
        self.progreso = tk.DoubleVar(value=0)

        # INDICADORES DE COMUNICACION (VALORES DE DEMOSTRACION)
        self.latencia = tk.StringVar(value="— ms")
        self.velocidad = tk.StringVar(value="— Mbps")
        self.senal = tk.StringVar(value="— %")
        self.tiempo = tk.StringVar(value="0.00 s")
        self.valor_latencia = 0
        self.valor_velocidad = 0
        self.valor_senal = 0

        self.indice_actual = -1
        self.en_transmision = False

        self.after_id = None
        self.tiempo_inicio = 0

        # DURACION DE CADA TRAMO EN SEGUNDOS
        self.duracion_segmento = 0.9
        self.duracion_total = 0

        self.anim_progreso = 0
        self.puntos_animacion = []

        # RUTAS DE COMUNICACION
        self.rutas = {

            "starlink": [
                "Computadora del usuario",
                "Router WiFi",
                "Antena receptora Starlink",
                "Satélite LEO",
                "Estación terrestre (Gateway)",
                "Red de Internet",
                "Destinatario"
            ],

            "direct": [
                "Teléfono móvil compatible",
                "Satélite LEO",
                "Infraestructura del operador",
                "Red móvil",
                "Destinatario"
            ]
        }

        self.crear_interfaz()

        self.dibujar_ruta()
        self.dibujar_arquitectura()

        self.ventana.bind(
            "<Configure>",
            self.detectar_cambio_tamano
        )

    # =========================================
    # CREAR INTERFAZ
    # =========================================

    def crear_interfaz(self):

        # ENCABEZADO
        encabezado = tk.Frame(
            self.ventana,
            bg="#142B45",
            height=95
        )

        encabezado.pack(fill="x")
        encabezado.pack_propagate(False)

        tk.Label(
            encabezado,
            text="SIMULADOR DE CONECTIVIDAD SATELITAL NTN Y LEO",
            font=("Segoe UI", 21, "bold"),
            bg="#142B45",
            fg="white"
        ).pack(pady=(17, 2))

        tk.Label(
            encabezado,
            text="STARLINK TRADICIONAL  |  DIRECT-TO-CELL  |  INDICADORES SIMULADOS",
            font=("Segoe UI", 10),
            bg="#142B45",
            fg="#AFC5DF"
        ).pack()

        # =====================================
        # CONTENEDOR CON DESPLAZAMIENTO (SCROLL)
        # El encabezado permanece fijo y el contenido
        # principal puede desplazarse verticalmente.
        # =====================================

        contenedor_scroll = tk.Frame(
            self.ventana,
            bg="#EEF2F7"
        )
        contenedor_scroll.pack(fill="both", expand=True)

        self.scroll_canvas = tk.Canvas(
            contenedor_scroll,
            bg="#EEF2F7",
            highlightthickness=0,
            borderwidth=0
        )
        self.scroll_canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar = ttk.Scrollbar(
            contenedor_scroll,
            orient="vertical",
            command=self.scroll_canvas.yview
        )
        scrollbar.pack(side="right", fill="y")

        self.scroll_canvas.configure(
            yscrollcommand=scrollbar.set
        )

        self.contenido_scroll = tk.Frame(
            self.scroll_canvas,
            bg="#EEF2F7"
        )

        self.ventana_scroll = self.scroll_canvas.create_window(
            (0, 0),
            window=self.contenido_scroll,
            anchor="nw"
        )

        self.contenido_scroll.bind(
            "<Configure>",
            self.actualizar_region_scroll
        )

        self.scroll_canvas.bind(
            "<Configure>",
            self.ajustar_ancho_scroll
        )

        # Activar la rueda del mouse al pasar sobre el contenido.
        self.scroll_canvas.bind("<Enter>", self.activar_rueda_scroll)
        self.scroll_canvas.bind("<Leave>", self.desactivar_rueda_scroll)

        # CONTENEDOR PRINCIPAL
        principal = tk.Frame(
            self.contenido_scroll,
            bg="#EEF2F7"
        )

        principal.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=15
        )

        principal.grid_columnconfigure(0, weight=1)
        principal.grid_columnconfigure(1, weight=2)
        principal.grid_rowconfigure(0, weight=1)

        # =====================================
        # PANEL IZQUIERDO
        # =====================================

        izquierda = tk.Frame(
            principal,
            bg="white",
            padx=18,
            pady=18
        )

        izquierda.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 9)
        )

        tk.Label(
            izquierda,
            text="Configuración",
            font=("Segoe UI", 16, "bold"),
            bg="white",
            fg="#142B45"
        ).pack(anchor="w", pady=(0, 18))

        tk.Label(
            izquierda,
            text="Seleccione la tecnología:",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#344054"
        ).pack(anchor="w")

        # STARLINK
        tk.Radiobutton(
            izquierda,
            text="Starlink tradicional",
            variable=self.tecnologia,
            value="starlink",
            command=self.cambiar_tecnologia,
            font=("Segoe UI", 10),
            bg="white",
            fg="#344054",
            activebackground="white",
            selectcolor="white"
        ).pack(anchor="w", pady=9)

        # DIRECT-TO-CELL
        tk.Radiobutton(
            izquierda,
            text="Direct-to-Cell",
            variable=self.tecnologia,
            value="direct",
            command=self.cambiar_tecnologia,
            font=("Segoe UI", 10),
            bg="white",
            fg="#344054",
            activebackground="white",
            selectcolor="white"
        ).pack(anchor="w", pady=5)

        # DESCRIPCION
        tk.Label(
            izquierda,
            text="Descripción:",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#344054"
        ).pack(anchor="w", pady=(18, 5))

        self.descripcion = tk.Label(
            izquierda,
            text="Conexión mediante computadora, router y antena Starlink.",
            font=("Segoe UI", 9),
            bg="white",
            fg="#667085",
            wraplength=230,
            justify="left"
        )

        self.descripcion.pack(anchor="w")

        # MENSAJE
        tk.Label(
            izquierda,
            text="Mensaje a transmitir:",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#344054"
        ).pack(anchor="w", pady=(22, 8))

        self.entrada = tk.Entry(
            izquierda,
            textvariable=self.mensaje,
            font=("Segoe UI", 10),
            relief="solid",
            bd=1
        )

        self.entrada.pack(
            fill="x",
            ipady=9
        )

        # BOTON INICIAR
        self.boton_iniciar = tk.Button(
            izquierda,
            text="INICIAR TRANSMISIÓN",
            command=self.iniciar_transmision,
            font=("Segoe UI", 10, "bold"),
            bg="#1677C8",
            fg="white",
            activebackground="#105D9E",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            pady=12
        )

        self.boton_iniciar.pack(
            fill="x",
            pady=(18, 10)
        )

        # BOTON REINICIAR
        tk.Button(
            izquierda,
            text="REINICIAR SIMULACIÓN",
            command=self.reiniciar,
            font=("Segoe UI", 9, "bold"),
            bg="#E9EEF5",
            fg="#344054",
            relief="flat",
            cursor="hand2",
            pady=10
        ).pack(fill="x")

        # ESTADO
        tk.Label(
            izquierda,
            text="Estado de la conexión:",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#344054"
        ).pack(anchor="w", pady=(25, 5))

        self.etiqueta_estado = tk.Label(
            izquierda,
            textvariable=self.estado,
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#D97706",
            wraplength=230,
            justify="left"
        )

        self.etiqueta_estado.pack(anchor="w")

        # =====================================
        # PANEL DERECHO
        # =====================================

        derecha = tk.Frame(
            principal,
            bg="white",
            padx=15,
            pady=12
        )

        derecha.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(9, 0)
        )

        # =====================================
        # PANEL DE INDICADORES DE COMUNICACION
        # =====================================
        panel_indicadores = tk.Frame(derecha, bg="white")
        panel_indicadores.pack(fill="x", pady=(12, 3))

        tk.Label(
            panel_indicadores,
            text="INDICADORES DE COMUNICACIÓN",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#142B45"
        ).pack(anchor="w", pady=(0, 7))

        tarjetas = tk.Frame(panel_indicadores, bg="white")
        tarjetas.pack(fill="x")

        for columna in range(4):
            tarjetas.grid_columnconfigure(columna, weight=1, uniform="indicadores")

        self.crear_tarjeta_indicador(
            tarjetas, 0, "LATENCIA", self.latencia, "Tiempo de respuesta", "#2563EB"
        )
        self.crear_tarjeta_indicador(
            tarjetas, 1, "VELOCIDAD", self.velocidad, "Tasa simulada", "#16865E"
        )
        self.crear_tarjeta_indicador(
            tarjetas, 2, "SEÑAL", self.senal, "Intensidad representativa", "#D97706"
        )
        self.crear_tarjeta_indicador(
            tarjetas, 3, "TIEMPO", self.tiempo, "Duración transcurrida", "#7C3AED"
        )

        tk.Label(
            derecha,
            text="Arquitectura de comunicación NTN",
            font=("Segoe UI", 15, "bold"),
            bg="white",
            fg="#142B45"
        ).pack(anchor="w")

        tk.Label(
            derecha,
            text="Representación animada del recorrido de los datos",
            font=("Segoe UI", 9),
            bg="white",
            fg="#667085"
        ).pack(anchor="w", pady=(3, 8))

        # CANVAS ARQUITECTURA
        self.anim_canvas = tk.Canvas(
            derecha,
            height=220,
            bg="#F1F6FC",
            highlightthickness=0
        )

        self.anim_canvas.pack(
            fill="x",
            pady=5
        )

        # ETAPAS
        tk.Label(
            derecha,
            text="Etapas de comunicación",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg="#142B45"
        ).pack(anchor="w", pady=(7, 4))

        self.canvas = tk.Canvas(
            derecha,
            height=115,
            bg="#F8FAFC",
            highlightthickness=0
        )

        self.canvas.pack(fill="x")

        # PROGRESO
        tk.Label(
            derecha,
            text="Progreso de transmisión",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#344054"
        ).pack(anchor="w", pady=(8, 5))

        estilo = ttk.Style()
        estilo.theme_use("clam")

        estilo.configure(
            "NTN.Horizontal.TProgressbar",
            troughcolor="#E5EAF0",
            background="#16865E",
            thickness=13
        )

        self.barra = ttk.Progressbar(
            derecha,
            variable=self.progreso,
            maximum=100,
            style="NTN.Horizontal.TProgressbar"
        )

        self.barra.pack(fill="x")

        # RESULTADO
        self.resultado = tk.Label(
            derecha,
            text="ESPERANDO TRANSMISIÓN...",
            font=("Segoe UI", 11, "bold"),
            bg="#F1F5F9",
            fg="#64748B",
            pady=10
        )

        self.resultado.pack(
            fill="x",
            pady=(9, 5)
        )

        # REGISTRO
        tk.Label(
            derecha,
            text="Registro de transmisión",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#344054"
        ).pack(anchor="w", pady=(5, 4))

        self.registro = tk.Text(
            derecha,
            height=3,
            font=("Consolas", 8),
            bg="#F8FAFC",
            fg="#344054",
            relief="flat",
            state="disabled",
            padx=8,
            pady=5
        )

        self.registro.pack(
            fill="both",
            expand=True
        )

        # PIE DE PAGINA
        tk.Label(
            self.contenido_scroll,
            text="Proyecto académico - Redes no terrestres (NTN) | 2026",
            font=("Segoe UI", 9),
            bg="#EEF2F7",
            fg="#667085"
        ).pack(pady=(0, 6))

    # =========================================
    # FUNCIONES DEL DESPLAZAMIENTO (SCROLL)
    # =========================================

    def actualizar_region_scroll(self, evento=None):
        """Actualiza el área desplazable según la altura del contenido."""
        self.scroll_canvas.configure(
            scrollregion=self.scroll_canvas.bbox("all")
        )

    def ajustar_ancho_scroll(self, evento):
        """Hace que el contenido use todo el ancho visible."""
        self.scroll_canvas.itemconfigure(
            self.ventana_scroll,
            width=evento.width
        )

    def activar_rueda_scroll(self, evento=None):
        """Activa la rueda del mouse mientras está sobre el área desplazable."""
        self.scroll_canvas.bind_all(
            "<MouseWheel>",
            self.mover_rueda_scroll
        )
        self.scroll_canvas.bind_all(
            "<Button-4>",
            self.mover_rueda_linux
        )
        self.scroll_canvas.bind_all(
            "<Button-5>",
            self.mover_rueda_linux
        )

    def desactivar_rueda_scroll(self, evento=None):
        """Desactiva los enlaces globales al salir del área desplazable."""
        self.scroll_canvas.unbind_all("<MouseWheel>")
        self.scroll_canvas.unbind_all("<Button-4>")
        self.scroll_canvas.unbind_all("<Button-5>")

    def mover_rueda_scroll(self, evento):
        """Desplazamiento para ruedas de mouse en Windows y macOS."""
        self.scroll_canvas.yview_scroll(
            int(-1 * (evento.delta / 120)),
            "units"
        )

    def mover_rueda_linux(self, evento):
        """Desplazamiento para ruedas de mouse en Linux."""
        if evento.num == 4:
            self.scroll_canvas.yview_scroll(-1, "units")
        elif evento.num == 5:
            self.scroll_canvas.yview_scroll(1, "units")


    # =========================================
    # CREAR TARJETAS DE INDICADORES
    # =========================================

    def crear_tarjeta_indicador(self, contenedor, columna, titulo, variable, detalle, color):

        tarjeta = tk.Frame(
            contenedor,
            bg="#F8FAFC",
            highlightbackground="#E2E8F0",
            highlightthickness=1,
            padx=8,
            pady=8
        )
        tarjeta.grid(row=0, column=columna, sticky="nsew", padx=3)

        tk.Label(
            tarjeta,
            text=titulo,
            font=("Segoe UI", 8, "bold"),
            bg="#F8FAFC",
            fg="#64748B"
        ).pack(anchor="w")

        tk.Label(
            tarjeta,
            textvariable=variable,
            font=("Segoe UI", 16, "bold"),
            bg="#F8FAFC",
            fg=color
        ).pack(anchor="w", pady=(3, 1))

        tk.Label(
            tarjeta,
            text=detalle,
            font=("Segoe UI", 7),
            bg="#F8FAFC",
            fg="#64748B",
            wraplength=135,
            justify="left"
        ).pack(anchor="w")

    # =========================================
    # CONFIGURAR INDICADORES SIMULADOS
    # =========================================

    def configurar_indicadores(self):

        # Rangos ilustrativos elegidos para diferenciar ambas arquitecturas.
        # No son especificaciones ni resultados de mediciones reales.
        if self.tecnologia.get() == "starlink":
            self.valor_latencia = random.randint(25, 60)
            self.valor_velocidad = round(random.uniform(40, 120), 1)
            self.valor_senal = random.randint(75, 99)
        else:
            self.valor_latencia = random.randint(80, 180)
            self.valor_velocidad = round(random.uniform(1, 10), 1)
            self.valor_senal = random.randint(55, 90)

        self.latencia.set(f"{self.valor_latencia} ms")
        self.velocidad.set(f"{self.valor_velocidad:.1f} Mbps")
        self.senal.set(f"{self.valor_senal} %")
        self.tiempo.set("0.00 s")

    def actualizar_indicador_tiempo(self, tiempo_transcurrido):

        self.tiempo.set(f"{tiempo_transcurrido:.2f} s")

    def reiniciar_indicadores(self):

        self.latencia.set("— ms")
        self.velocidad.set("— Mbps")
        self.senal.set("— %")
        self.tiempo.set("0.00 s")
        self.valor_latencia = 0
        self.valor_velocidad = 0
        self.valor_senal = 0

    # =========================================
    # CAMBIAR TECNOLOGIA
    # =========================================

    def cambiar_tecnologia(self):

        if self.en_transmision:
            return

        if self.tecnologia.get() == "starlink":

            self.descripcion.config(
                text="Conexión mediante computadora, router, antena Starlink y satélite LEO."
            )

        else:

            self.descripcion.config(
                text="Conexión directa entre un teléfono móvil compatible y un satélite LEO."
            )

        self.reiniciar()

    # =========================================
    # DIBUJAR ARQUITECTURA
    # =========================================

    def dibujar_arquitectura(self):

        c = self.anim_canvas
        c.delete("all")

        ancho = max(c.winfo_width(), 620)
        centro = ancho / 2

        # ESTRELLAS
        estrellas = [
            (45, 35), (120, 75), (210, 30),
            (330, 100), (480, 35), (570, 80),
            (690, 35), (760, 100)
        ]

        for x, y in estrellas:

            if x < ancho:

                c.create_oval(
                    x, y, x + 3, y + 3,
                    fill="#B5C8DB",
                    outline=""
                )

        # TIERRA
        c.create_arc(
            -80, 145,
            ancho + 80, 390,
            start=0,
            extent=180,
            fill="#CDE5F6",
            outline="#7CAED3",
            width=2,
            style="pieslice"
        )

        c.create_text(
            centro,
            204,
            text="TIERRA",
            font=("Segoe UI", 9, "bold"),
            fill="#37678B"
        )

        # SATELITE LEO
        sx = centro
        sy = 48

        c.create_rectangle(
            sx - 13, sy - 9,
            sx + 13, sy + 9,
            fill="#D8E0E9",
            outline="#64748B",
            width=2
        )

        c.create_rectangle(
            sx - 42, sy - 6,
            sx - 15, sy + 6,
            fill="#3979B8",
            outline="#24517A"
        )

        c.create_rectangle(
            sx + 15, sy - 6,
            sx + 42, sy + 6,
            fill="#3979B8",
            outline="#24517A"
        )

        c.create_text(
            sx,
            sy - 24,
            text="SATÉLITE LEO",
            font=("Segoe UI", 10, "bold"),
            fill="#142B45"
        )

        # =====================================
        # STARLINK TRADICIONAL
        # =====================================

        if self.tecnologia.get() == "starlink":

            puntos = [
                (55, 145, "PC"),
                (ancho * 0.25, 145, "ROUTER"),
                (ancho * 0.38, 145, "ANTENA"),
                (sx, sy + 12, "SATÉLITE"),
                (ancho * 0.62, 145, "GATEWAY"),
                (ancho * 0.78, 145, "INTERNET"),
                (ancho - 55, 145, "DESTINO")
            ]

            self.puntos_animacion = [
                (x, y) for x, y, nombre in puntos
            ]

        # =====================================
        # DIRECT-TO-CELL
        # =====================================

        else:

            puntos = [
                (75, 145, "CELULAR"),
                (sx, sy + 12, "SATÉLITE"),
                (ancho * 0.58, 145, "OPERADOR"),
                (ancho * 0.78, 145, "RED MÓVIL"),
                (ancho - 75, 145, "DESTINO")
            ]

            self.puntos_animacion = [
                (x, y) for x, y, nombre in puntos
            ]

        # DIBUJAR CONEXIONES
        for i in range(len(puntos) - 1):

            x1, y1, _ = puntos[i]
            x2, y2, _ = puntos[i + 1]

            # Enlaces satelitales
            if self.tecnologia.get() == "starlink":

                enlace_satelital = i in (2, 3)

            else:

                enlace_satelital = i in (0, 1)

            c.create_line(
                x1, y1,
                x2, y2,
                fill="#80A3C3",
                width=2,
                dash=(5, 4) if enlace_satelital else ()
            )

        # DIBUJAR DISPOSITIVOS
        for x, y, nombre in puntos:

            c.create_oval(
                x - 14, y - 14,
                x + 14, y + 14,
                fill="#FFFFFF",
                outline="#3979B8",
                width=2
            )

            c.create_text(
                x,
                y,
                text="●",
                fill="#3979B8",
                font=("Segoe UI", 9)
            )

            if nombre != "SATÉLITE":

                c.create_text(
                    x,
                    y + 25,
                    text=nombre,
                    fill="#344054",
                    font=("Segoe UI", 8, "bold")
                )

        # INDICADOR SATELITAL
        c.create_oval(
            sx - 4, sy - 4,
            sx + 4, sy + 4,
            fill="#F59E0B",
            outline=""
        )

        # PAQUETE DE DATOS
        self.paquete = c.create_oval(
            -10, -10, 10, 10,
            fill="#16A36A",
            outline="white",
            width=2,
            state="hidden"
        )

        # LEYENDA
        c.create_text(
            12, 10,
            text="● Usuario     ● Satélite LEO     ● Destino",
            anchor="nw",
            font=("Segoe UI", 8),
            fill="#64748B"
        )

        # RESTAURAR POSICION DEL PAQUETE
        if self.en_transmision:
            self.mover_paquete()

    # =========================================
    # MOVER PAQUETE DE DATOS
    # =========================================

    def mover_paquete(self):

        if not self.puntos_animacion:
            return

        puntos = self.puntos_animacion

        cantidad = len(puntos) - 1

        if cantidad <= 0:
            return

        posicion = self.anim_progreso * cantidad

        indice = min(
            int(posicion),
            cantidad - 1
        )

        fraccion = posicion - indice

        x1, y1 = puntos[indice]
        x2, y2 = puntos[indice + 1]

        x = x1 + (x2 - x1) * fraccion
        y = y1 + (y2 - y1) * fraccion

        self.anim_canvas.coords(
            self.paquete,
            x - 8, y - 8,
            x + 8, y + 8
        )

        self.anim_canvas.itemconfigure(
            self.paquete,
            state="normal"
        )

    # =========================================
    # DETECTAR CAMBIO DE TAMAÑO
    # =========================================

    def detectar_cambio_tamano(self, evento):

        if evento.widget == self.ventana:

            if hasattr(self, "anim_canvas"):

                self.ventana.after_idle(
                    self.dibujar_arquitectura
                )

    # =========================================
    # DIBUJAR ETAPAS DE COMUNICACION
    # =========================================

    def dibujar_ruta(self):

        self.canvas.delete("all")

        ruta = self.rutas[self.tecnologia.get()]

        ancho = max(
            self.canvas.winfo_width(),
            500
        )

        for i, etapa in enumerate(ruta):

            columna = i // 4
            fila = i % 4

            x = 20 + columna * (ancho / 2)
            y = 15 + fila * 29

            if i <= self.indice_actual:

                color = "#16865E"
                texto_color = "#16865E"

            else:

                color = "#CBD5E1"
                texto_color = "#667085"

            self.canvas.create_oval(
                x, y,
                x + 13, y + 13,
                fill=color,
                outline=color
            )

            self.canvas.create_text(
                x + 23,
                y + 7,
                text=etapa,
                anchor="w",
                font=("Segoe UI", 8, "bold"),
                fill=texto_color
            )

    # =========================================
    # ESCRIBIR REGISTRO
    # =========================================

    def escribir_registro(self, texto):

        self.registro.config(state="normal")

        self.registro.insert(
            "end",
            texto + "\n"
        )

        self.registro.see("end")

        self.registro.config(state="disabled")

    # =========================================
    # INICIAR TRANSMISION
    # =========================================

    def iniciar_transmision(self):

        if self.en_transmision:
            return

        mensaje = self.mensaje.get().strip()

        if not mensaje:

            messagebox.showwarning(
                "Mensaje requerido",
                "Ingrese un mensaje antes de iniciar la transmisión."
            )

            return

        self.en_transmision = True

        self.indice_actual = 0
        self.anim_progreso = 0

        self.progreso.set(0)

        self.dibujar_ruta()
        self.dibujar_arquitectura()

        ruta = self.rutas[self.tecnologia.get()]

        # CALCULAR DURACION TOTAL
        cantidad_segmentos = len(
            self.puntos_animacion
        ) - 1

        self.duracion_total = (
            cantidad_segmentos *
            self.duracion_segmento
        )

        # REGISTRAR TIEMPO INICIAL Y PREPARAR INDICADORES
        self.tiempo_inicio = time.perf_counter()
        self.configurar_indicadores()

        # ACTUALIZAR ESTADO
        self.estado.set(
            "Transmitiendo información..."
        )

        self.etiqueta_estado.config(
            fg="#1677C8"
        )

        self.resultado.config(
            text="TRANSMITIENDO INFORMACIÓN...",
            bg="#E0F2FE",
            fg="#1677C8"
        )

        self.boton_iniciar.config(
            state="disabled"
        )

        # LIMPIAR REGISTRO
        self.registro.config(state="normal")
        self.registro.delete("1.0", "end")
        self.registro.config(state="disabled")

        nombre = (
            "STARLINK TRADICIONAL"
            if self.tecnologia.get() == "starlink"
            else "DIRECT-TO-CELL"
        )

        self.escribir_registro(
            "TECNOLOGÍA: " + nombre
        )

        self.escribir_registro(
            "MENSAJE: " + mensaje
        )

        self.escribir_registro(
            "-----------------------------"
        )

        self.escribir_registro(
            "Iniciando transmisión..."
        )
        self.escribir_registro(
            f"Indicadores simulados: latencia {self.valor_latencia} ms | "
            f"velocidad {self.valor_velocidad:.1f} Mbps | señal {self.valor_senal}%"
        )

        # INICIAR UN UNICO TEMPORIZADOR
        self.actualizar_transmision()

    # =========================================
    # ACTUALIZAR TRANSMISION SINCRONIZADA
    # =========================================

    def actualizar_transmision(self):

        if not self.en_transmision:
            return

        # TIEMPO TRANSCURRIDO
        tiempo_transcurrido = (
            time.perf_counter() - self.tiempo_inicio
        )
        self.actualizar_indicador_tiempo(tiempo_transcurrido)

        # PROGRESO GENERAL
        progreso = min(
            tiempo_transcurrido / self.duracion_total,
            1.0
        )

        self.anim_progreso = progreso

        # CALCULAR ETAPA ACTUAL
        ruta = self.rutas[self.tecnologia.get()]

        cantidad_segmentos = len(ruta) - 1

        indice = min(
            int(progreso * cantidad_segmentos),
            len(ruta) - 1
        )

        # ACTUALIZAR ETAPA CUANDO LLEGA EL PAQUETE
        if indice != self.indice_actual:

            self.indice_actual = indice

            self.dibujar_ruta()

            self.escribir_registro(
                "[OK] " + ruta[indice]
            )

        # MOVER PAQUETE
        self.mover_paquete()

        # ACTUALIZAR BARRA
        self.progreso.set(
            progreso * 100
        )

        # FINALIZAR O CONTINUAR
        if progreso >= 1.0:

            self.finalizar_transmision()

        else:

            self.after_id = self.ventana.after(
                25,
                self.actualizar_transmision
            )

    # =========================================
    # FINALIZAR TRANSMISION
    # =========================================

    def finalizar_transmision(self):

        self.en_transmision = False

        self.after_id = None

        ruta = self.rutas[self.tecnologia.get()]

        # COMPLETAR TODAS LAS ETAPAS
        self.indice_actual = len(ruta) - 1

        self.dibujar_ruta()

        # LLEVAR PAQUETE AL DESTINATARIO
        self.anim_progreso = 1.0

        self.mover_paquete()

        # COMPLETAR PROGRESO
        self.progreso.set(100)

        # ACTUALIZAR ESTADO
        self.estado.set(
            "MENSAJE ENTREGADO CORRECTAMENTE"
        )

        self.etiqueta_estado.config(
            fg="#16865E"
        )

        # RESULTADO FINAL
        self.resultado.config(
            text="✓ TRANSMISIÓN COMPLETADA - MENSAJE ENTREGADO",
            bg="#DCFCE7",
            fg="#15803D"
        )

        # FIJAR TIEMPO FINAL Y REGISTRO DE INDICADORES
        tiempo_final = time.perf_counter() - self.tiempo_inicio
        self.actualizar_indicador_tiempo(tiempo_final)

        # REGISTRO FINAL
        self.escribir_registro(
            "-----------------------------"
        )
        self.escribir_registro(
            f"Latencia simulada: {self.valor_latencia} ms"
        )
        self.escribir_registro(
            f"Velocidad simulada: {self.valor_velocidad:.1f} Mbps"
        )
        self.escribir_registro(
            f"Intensidad de señal: {self.valor_senal}%"
        )
        self.escribir_registro(
            f"Tiempo de entrega: {tiempo_final:.2f} s"
        )
        self.escribir_registro(
            "TRANSMISIÓN SIMULADA EXITOSA"
        )

        self.escribir_registro(
            "Estado: ENTREGADO"
        )

        # HABILITAR BOTON
        self.boton_iniciar.config(
            state="normal"
        )

    # =========================================
    # REINICIAR SIMULACION
    # =========================================

    def reiniciar(self):

        # CANCELAR TEMPORIZADOR
        if self.after_id is not None:

            self.ventana.after_cancel(
                self.after_id
            )

            self.after_id = None

        self.en_transmision = False

        self.indice_actual = -1
        self.anim_progreso = 0

        self.progreso.set(0)
        self.reiniciar_indicadores()

        # RESTAURAR ESTADO
        self.estado.set(
            "Esperando transmisión..."
        )

        self.etiqueta_estado.config(
            fg="#D97706"
        )

        self.resultado.config(
            text="ESPERANDO TRANSMISIÓN...",
            bg="#F1F5F9",
            fg="#64748B"
        )

        self.boton_iniciar.config(
            state="normal"
        )

        # LIMPIAR REGISTRO
        self.registro.config(state="normal")
        self.registro.delete("1.0", "end")
        self.registro.config(state="disabled")

        # RESTAURAR ARQUITECTURA
        self.dibujar_ruta()
        self.dibujar_arquitectura()


# =============================================
# EJECUTAR APLICACION
# =============================================

if __name__ == "__main__":

    ventana = tk.Tk()

    aplicacion = SimuladorNTN(ventana)

    ventana.mainloop()
