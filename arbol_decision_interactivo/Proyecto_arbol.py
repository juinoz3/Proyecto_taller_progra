#================================================================
# ARBOL DE DECISION INTERACTIVO
# Taller de Programacion | Python | Programacion Orientada a Objetos
# Tema: cosas de playa
#================================================================
# Descripcion:
# Este programa intenta adivinar el elemento que piensa el usuario.
# Hace preguntas que solo se responden con Si o No. Cuando falla,
# aprende una respuesta nueva y guarda el arbol para futuras partidas.
#
#Entradas:
# - Respuestas Si/No durante la partida.
# - Una respuesta nueva, una pregunta diferenciadora y su orientacion
#   (Si/No) cuando el programa no logra adivinar.
# - Un archivo JSON cuando se desea cargar un arbol guardado.
#
#Salidas:
# - Preguntas y posibles respuestas en la ventana grafica.
# - Mensajes de acierto, aprendizaje y validacion.
# - Archivos JSON con el arbol completo y actualizado.
#
# ================================================================

import json
import os
import tkinter as tk
from tkinter import filedialog, messagebox


# ------------------------------
# CONFIGURACION VISUAL
# ------------------------------
COLOR_FONDO = "#F2F8F8"
COLOR_PANEL = "#FFFFFF"
COLOR_PRINCIPAL = "#087E8B"
COLOR_OSCURO = "#12343B"
COLOR_SECUNDARIO = "#DFF3F2"
COLOR_TEXTO = "#29434A"
COLOR_ERROR = "#B23A48"
FUENTE = "Segoe UI"


# ================================================================
# CLASE NODO
# Representa cada pregunta o respuesta final del arbol binario.
# ================================================================
class Nodo:
    def __init__(self, texto, es_pregunta=False, hijo_si=None, hijo_no=None):
        self.texto = texto
        self.es_pregunta = es_pregunta
        self.hijo_si = hijo_si
        self.hijo_no = hijo_no

    def es_hoja(self):
        # Una respuesta final es una hoja y no tiene hijos.
        return not self.es_pregunta


# ================================================================
# CLASE ARBOLDECISION
# Controla el recorrido, el aprendizaje y la estructura del arbol.
# ================================================================
class ArbolDecision:
    def __init__(self, raiz=None):
        self.raiz = raiz
        self.actual = raiz

    def crear_arbol_inicial(self):
        # Arbol minimo solicitado: una pregunta y dos respuestas.
        self.raiz = Nodo(
            "¿Se utiliza normalmente en la playa?",
            True,
            Nodo("sombrilla"),
            Nodo("computadora")
        )
        self.reiniciar()

    def reiniciar(self):
        # Cada partida nueva comienza desde la raiz.
        self.actual = self.raiz

    def responder(self, respuesta_si):
        # Avanza por la rama elegida por el usuario.
        if self.actual is None or self.actual.es_hoja():
            return False

        if respuesta_si:
            self.actual = self.actual.hijo_si
        else:
            self.actual = self.actual.hijo_no

        return self.actual is not None

    def aprender(self, respuesta_nueva, pregunta, respuesta_si):
        # Reemplaza la respuesta incorrecta por una pregunta nueva.
        if self.actual is None or not self.actual.es_hoja():
            return False

        respuesta_anterior = self.actual
        nodo_nuevo = Nodo(respuesta_nueva)
        pregunta_nueva = Nodo(pregunta, True)

        # La respuesta nueva y la anterior se ubican segun la orientacion.
        if respuesta_si:
            pregunta_nueva.hijo_si = nodo_nuevo
            pregunta_nueva.hijo_no = respuesta_anterior
        else:
            pregunta_nueva.hijo_si = respuesta_anterior
            pregunta_nueva.hijo_no = nodo_nuevo

        if self.raiz is respuesta_anterior:
            self.raiz = pregunta_nueva
        else:
            self._reemplazar_nodo(self.raiz, respuesta_anterior, pregunta_nueva)

        self.reiniciar()
        return True

    def _reemplazar_nodo(self, nodo, anterior, nuevo):
        # Busca la hoja anterior y conecta alli la pregunta nueva.
        if nodo is None or nodo.es_hoja():
            return False

        if nodo.hijo_si is anterior:
            nodo.hijo_si = nuevo
            return True
        if nodo.hijo_no is anterior:
            nodo.hijo_no = nuevo
            return True

        return (self._reemplazar_nodo(nodo.hijo_si, anterior, nuevo) or
                self._reemplazar_nodo(nodo.hijo_no, anterior, nuevo))

    def a_diccionario(self):
        # Convierte todos los nodos a una estructura que JSON puede guardar.
        return self._nodo_a_diccionario(self.raiz)

    def _nodo_a_diccionario(self, nodo):
        if nodo is None:
            return None
        return {
            "texto": nodo.texto,
            "es_pregunta": nodo.es_pregunta,
            "hijo_si": self._nodo_a_diccionario(nodo.hijo_si),
            "hijo_no": self._nodo_a_diccionario(nodo.hijo_no)
        }

    @classmethod
    def desde_diccionario(cls, datos):
        # Reconstruye el arbol completo a partir de los datos JSON.
        arbol = cls(cls._crear_nodo(datos))
        arbol.reiniciar()
        return arbol

    @staticmethod
    def _crear_nodo(datos):
        if not isinstance(datos, dict):
            raise ValueError("La estructura del arbol no es valida.")

        texto = datos.get("texto")
        es_pregunta = datos.get("es_pregunta")
        hijo_si = datos.get("hijo_si")
        hijo_no = datos.get("hijo_no")

        if not isinstance(texto, str) or not texto.strip():
            raise ValueError("Se encontro un nodo sin texto.")
        if not isinstance(es_pregunta, bool):
            raise ValueError("El tipo de nodo no es valido.")

        if es_pregunta:
            if hijo_si is None or hijo_no is None:
                raise ValueError("Cada pregunta debe tener una rama Si y una rama No.")
            hijo_si = ArbolDecision._crear_nodo(hijo_si)
            hijo_no = ArbolDecision._crear_nodo(hijo_no)
        elif hijo_si is not None or hijo_no is not None:
            raise ValueError("Una respuesta final no puede tener hijos.")

        return Nodo(texto.strip(), es_pregunta, hijo_si, hijo_no)

    def contar_respuestas(self):
        return self._contar_nodos(self.raiz, False)

    def contar_preguntas(self):
        return self._contar_nodos(self.raiz, True)

    def _contar_nodos(self, nodo, contar_preguntas):
        if nodo is None:
            return 0
        if contar_preguntas and nodo.es_pregunta:
            actual = 1
        elif not contar_preguntas and nodo.es_hoja():
            actual = 1
        else:
            actual = 0
        return actual + self._contar_nodos(nodo.hijo_si, contar_preguntas) + self._contar_nodos(nodo.hijo_no, contar_preguntas)

    def obtener_resumen(self):
        return {
            "preguntas": self.contar_preguntas(),
            "respuestas": self.contar_respuestas(),
            "nodos": self.contar_preguntas() + self.contar_respuestas()
        }

    def obtener_texto_arbol(self):
        # Devuelve una version legible del arbol para la ventana de consulta.
        lineas = []
        self._agregar_lineas(self.raiz, "", "RAIZ", lineas)
        return "\n".join(lineas)

    def _agregar_lineas(self, nodo, prefijo, rama, lineas):
        if nodo is None:
            return
        lineas.append(prefijo + rama + ": " + nodo.texto)
        if nodo.es_pregunta:
            self._agregar_lineas(nodo.hijo_si, prefijo + "    ", "SI", lineas)
            self._agregar_lineas(nodo.hijo_no, prefijo + "    ", "NO", lineas)


# ================================================================
# CLASE GESTORARCHIVOS
# Se encarga exclusivamente de cargar y guardar archivos JSON.
# ================================================================
class GestorArchivos:
    def guardar(self, arbol, ruta):
        if not ruta:
            raise ValueError("No se ha indicado donde guardar el archivo.")
        with open(ruta, "w", encoding="utf-8") as archivo:
            json.dump(arbol.a_diccionario(), archivo, ensure_ascii=False, indent=4)

    def cargar(self, ruta):
        if not os.path.isfile(ruta):
            raise FileNotFoundError("El archivo seleccionado no existe.")
        if os.path.getsize(ruta) == 0:
            raise ValueError("El archivo seleccionado esta vacio.")
        with open(ruta, "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)
        return ArbolDecision.desde_diccionario(datos)


# ================================================================
# CLASE INTERFAZJUEGO
# Administra las pantallas y recibe las acciones del usuario.
# La logica del arbol y los archivos se mantiene en sus propias clases.
# ================================================================
class InterfazJuego:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Adivina en que estoy pensando | Edicion Playa")
        self.ventana.geometry("900x650")
        self.ventana.minsize(780, 580)
        self.ventana.configure(bg=COLOR_FONDO)

        self.arbol = ArbolDecision()
        self.arbol.crear_arbol_inicial()
        self.gestor = GestorArchivos()
        self.ruta_actual = os.path.join(os.path.dirname(os.path.abspath(__file__)), "arbol_actual.json")
        self.partida_activa = False

        # Recupera el conocimiento guardado en la ejecucion anterior.
        if os.path.isfile(self.ruta_actual):
            try:
                self.arbol = self.gestor.cargar(self.ruta_actual)
            except (OSError, ValueError, json.JSONDecodeError):
                # Si el archivo no sirve, se conserva el arbol inicial.
                self.arbol.crear_arbol_inicial()

        self.mostrar_inicio()

    # ------------------------------
    # ELEMENTOS GENERALES DE VENTANA
    # ------------------------------
    def limpiar(self):
        for elemento in self.ventana.winfo_children():
            elemento.destroy()

    def crear_encabezado(self, subtitulo):
        encabezado = tk.Frame(self.ventana, bg=COLOR_PRINCIPAL, height=115)
        encabezado.pack(fill="x")
        encabezado.pack_propagate(False)
        tk.Label(encabezado, text="☀  ADIVINA EN QUE ESTOY PENSANDO", bg=COLOR_PRINCIPAL,
                 fg="white", font=(FUENTE, 21, "bold")).pack(pady=(22, 5))
        tk.Label(encabezado, text=subtitulo, bg=COLOR_PRINCIPAL,
                 fg="#E5FFFF", font=(FUENTE, 10)).pack()

    def crear_panel(self):
        panel = tk.Frame(self.ventana, bg=COLOR_PANEL, highlightthickness=1,
                         highlightbackground="#D5E5E5")
        panel.pack(fill="both", expand=True, padx=35, pady=25)
        return panel

    def crear_boton(self, padre, texto, comando, principal=False, ancho=22):
        color = COLOR_PRINCIPAL if principal else COLOR_SECUNDARIO
        texto_color = "white" if principal else COLOR_OSCURO
        return tk.Button(padre, text=texto, command=comando, width=ancho,
                         font=(FUENTE, 10, "bold"), bg=color, fg=texto_color,
                         activebackground="#0A6872", activeforeground="white",
                         relief="flat", cursor="hand2", padx=10, pady=10,
                         bd=0)

    def mostrar_estado_archivo(self, padre):
        nombre = os.path.basename(self.ruta_actual) if self.ruta_actual else "Arbol por defecto"
        tk.Label(padre, text="Archivo activo: " + nombre, bg=COLOR_PANEL,
                 fg="#668087", font=(FUENTE, 9)).pack(pady=(12, 0))

    # ------------------------------
    # PANTALLA PRINCIPAL
    # ------------------------------
    def mostrar_inicio(self):
        self.limpiar()
        self.crear_encabezado("Un juego de preguntas, respuestas y aprendizaje")
        panel = self.crear_panel()

        tk.Label(panel, text="Piensa en algo relacionado con la playa",
                 bg=COLOR_PANEL, fg=COLOR_OSCURO,
                 font=(FUENTE, 20, "bold")).pack(pady=(35, 8))
        tk.Label(panel,
                 text="Yo intentare descubrirlo haciendo preguntas que solo puedes responder\ncon SI o NO. Si me equivoco, puedes ensenarme algo nuevo.",
                 bg=COLOR_PANEL, fg=COLOR_TEXTO, font=(FUENTE, 11),
                 justify="center").pack(pady=(0, 22))

        fila = tk.Frame(panel, bg=COLOR_PANEL)
        fila.pack(pady=5)
        self.crear_boton(fila, "▶  Iniciar partida", self.iniciar_partida, True).grid(row=0, column=0, padx=7, pady=7)
        self.crear_boton(fila, "📂  Cargar arbol", self.cargar_arbol).grid(row=0, column=1, padx=7, pady=7)

        fila2 = tk.Frame(panel, bg=COLOR_PANEL)
        fila2.pack(pady=3)
        self.crear_boton(fila2, "💾  Guardar arbol", self.guardar_arbol).grid(row=0, column=0, padx=7, pady=7)
        self.crear_boton(fila2, "🧠  Ver conocimiento", self.mostrar_conocimiento).grid(row=0, column=1, padx=7, pady=7)

        fila3 = tk.Frame(panel, bg=COLOR_PANEL)
        fila3.pack(pady=3)
        self.crear_boton(fila3, "Guardar como...", self.guardar_como, ancho=18).grid(row=0, column=0, padx=7, pady=7)
        self.crear_boton(fila3, "Salir", self.ventana.destroy, ancho=18).grid(row=0, column=1, padx=7, pady=7)

        resumen = self.arbol.obtener_resumen()
        tk.Label(panel, text="Mi conocimiento actual:  " + str(resumen["respuestas"]) +
                 " respuestas  |  " + str(resumen["preguntas"]) + " preguntas",
                 bg=COLOR_PANEL, fg=COLOR_PRINCIPAL,
                 font=(FUENTE, 10, "bold")).pack(pady=(20, 4))
        self.mostrar_estado_archivo(panel)

    # ------------------------------
    # CARGAR Y GUARDAR
    # ------------------------------
    def cargar_arbol(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar un arbol de decision",
            filetypes=[("Archivos JSON", "*.json"), ("Todos los archivos", "*.*")]
        )
        if not ruta:
            return
        try:
            arbol_nuevo = self.gestor.cargar(ruta)
            self.arbol = arbol_nuevo
            self.ruta_actual = ruta
            messagebox.showinfo("Arbol cargado", "El archivo se cargo correctamente.\nYa puedes jugar con este conocimiento.")
            self.mostrar_inicio()
        except (OSError, ValueError, json.JSONDecodeError) as error:
            self.arbol = ArbolDecision()
            self.arbol.crear_arbol_inicial()
            self.ruta_actual = os.path.join(os.path.dirname(os.path.abspath(__file__)), "arbol_actual.json")
            messagebox.showerror("No se pudo cargar el archivo",
                                 str(error) + "\n\nSe continuara con el arbol inicial por defecto.")
            self.mostrar_inicio()

    def guardar_arbol(self, mostrar_mensaje=True):
        try:
            self.gestor.guardar(self.arbol, self.ruta_actual)
            if mostrar_mensaje:
                messagebox.showinfo("Guardado", "El arbol se guardo correctamente en:\n" + self.ruta_actual)
            return True
        except (OSError, ValueError) as error:
            messagebox.showerror("Error al guardar", "No fue posible guardar el arbol.\n" + str(error))
            return False

    def guardar_como(self):
        ruta = filedialog.asksaveasfilename(
            title="Guardar arbol como",
            defaultextension=".json",
            filetypes=[("Archivo JSON", "*.json")],
            initialfile="mi_arbol_de_playa.json"
        )
        if not ruta:
            return
        ruta_anterior = self.ruta_actual
        self.ruta_actual = ruta
        if not self.guardar_arbol(False):
            self.ruta_actual = ruta_anterior
            return
        messagebox.showinfo("Guardado", "Se creo una copia del arbol en:\n" + ruta)
        self.mostrar_inicio()

    # ------------------------------
    # PARTIDA Y RECORRIDO DEL ARBOL
    # ------------------------------
    def iniciar_partida(self):
        self.arbol.reiniciar()
        self.partida_activa = True
        self.mostrar_nodo_actual()

    def mostrar_nodo_actual(self):
        self.limpiar()
        self.crear_encabezado("Responde con sinceridad para que pueda aprender")
        panel = self.crear_panel()
        nodo = self.arbol.actual

        if nodo is None:
            messagebox.showerror("Arbol incompleto", "No se encontro un nodo para continuar.")
            self.mostrar_inicio()
            return

        if nodo.es_pregunta:
            tk.Label(panel, text="PREGUNTA", bg=COLOR_PANEL, fg=COLOR_PRINCIPAL,
                     font=(FUENTE, 11, "bold")).pack(pady=(65, 12))
            tk.Label(panel, text=nodo.texto, bg=COLOR_PANEL, fg=COLOR_OSCURO,
                     font=(FUENTE, 22, "bold"), wraplength=680,
                     justify="center").pack(pady=20)
            fila = tk.Frame(panel, bg=COLOR_PANEL)
            fila.pack(pady=22)
            self.crear_boton(fila, "✓  SI", lambda: self.responder(True), True, 18).grid(row=0, column=0, padx=12)
            self.crear_boton(fila, "✕  NO", lambda: self.responder(False), False, 18).grid(row=0, column=1, padx=12)
        else:
            self.mostrar_adivinanza(panel)

        self.crear_boton(panel, "Volver al inicio", self.confirmar_volver, ancho=18).pack(side="bottom", pady=15)

    def responder(self, respuesta_si):
        if self.arbol.responder(respuesta_si):
            self.mostrar_nodo_actual()
        else:
            messagebox.showerror("Error", "No fue posible avanzar por esa rama del arbol.")
            self.mostrar_inicio()

    def mostrar_adivinanza(self, panel):
        tk.Label(panel, text="¡CREO QUE YA LO SE!", bg=COLOR_PANEL,
                 fg=COLOR_PRINCIPAL, font=(FUENTE, 13, "bold")).pack(pady=(70, 15))
        tk.Label(panel, text="¿Estabas pensando en...", bg=COLOR_PANEL,
                 fg=COLOR_TEXTO, font=(FUENTE, 13)).pack(pady=5)
        tk.Label(panel, text=self.arbol.actual.texto + "?", bg=COLOR_PANEL,
                 fg=COLOR_OSCURO, font=(FUENTE, 25, "bold")).pack(pady=12)
        fila = tk.Frame(panel, bg=COLOR_PANEL)
        fila.pack(pady=22)
        self.crear_boton(fila, "¡Si, acertaste!", self.ganar, True, 20).grid(row=0, column=0, padx=10)
        self.crear_boton(fila, "No, te equivocaste", self.mostrar_aprendizaje, False, 20).grid(row=0, column=1, padx=10)

    def ganar(self):
        self.partida_activa = False
        self.mostrar_resultado("¡Esta vez acerte!", "Gracias por jugar conmigo.\nMi arbol sigue igual y esta listo para otra partida.", "¡Adivinanza resuelta!")

    # ------------------------------
    # APRENDIZAJE Y VALIDACIONES
    # ------------------------------
    def mostrar_aprendizaje(self):
        self.limpiar()
        self.crear_encabezado("Cada error es una oportunidad para aprender")
        panel = self.crear_panel()
        tk.Label(panel, text="¡Ensename la respuesta correcta!", bg=COLOR_PANEL,
                 fg=COLOR_OSCURO, font=(FUENTE, 19, "bold")).pack(pady=(20, 8))
        tk.Label(panel, text="Voy a conservar mi respuesta anterior y agregare una pregunta\npara poder distinguirlas la proxima vez.",
                 bg=COLOR_PANEL, fg=COLOR_TEXTO, font=(FUENTE, 10), justify="center").pack(pady=(0, 14))

        formulario = tk.Frame(panel, bg=COLOR_PANEL)
        formulario.pack(pady=4)
        tk.Label(formulario, text="¿En que estabas pensando?", bg=COLOR_PANEL,
                 fg=COLOR_TEXTO, font=(FUENTE, 10, "bold")).grid(row=0, column=0, sticky="w", pady=5)
        self.entrada_respuesta = tk.Entry(formulario, width=55, font=(FUENTE, 11), relief="solid", bd=1)
        self.entrada_respuesta.grid(row=1, column=0, ipady=6, pady=(0, 10))

        tk.Label(formulario, text="Escribe una pregunta que diferencie ambas respuestas:", bg=COLOR_PANEL,
                 fg=COLOR_TEXTO, font=(FUENTE, 10, "bold")).grid(row=2, column=0, sticky="w", pady=5)
        self.entrada_pregunta = tk.Entry(formulario, width=55, font=(FUENTE, 11), relief="solid", bd=1)
        self.entrada_pregunta.grid(row=3, column=0, ipady=6, pady=(0, 10))

        tk.Label(formulario, text="Para la respuesta nueva, ¿la respuesta a tu pregunta es...?",
                 bg=COLOR_PANEL, fg=COLOR_TEXTO,
                 font=(FUENTE, 10, "bold")).grid(row=4, column=0, sticky="w", pady=5)
        self.orientacion = tk.StringVar(value="")
        opciones = tk.Frame(formulario, bg=COLOR_PANEL)
        opciones.grid(row=5, column=0, sticky="w", pady=3)
        tk.Radiobutton(opciones, text="SI", variable=self.orientacion, value="si",
                       bg=COLOR_PANEL, font=(FUENTE, 10)).pack(side="left", padx=12)
        tk.Radiobutton(opciones, text="NO", variable=self.orientacion, value="no",
                       bg=COLOR_PANEL, font=(FUENTE, 10)).pack(side="left", padx=12)

        fila = tk.Frame(panel, bg=COLOR_PANEL)
        fila.pack(pady=15)
        self.crear_boton(fila, "Guardar y aprender", self.guardar_aprendizaje, True, 22).grid(row=0, column=0, padx=7)
        self.crear_boton(fila, "Cancelar", self.mostrar_inicio, False, 15).grid(row=0, column=1, padx=7)

    def guardar_aprendizaje(self):
        respuesta = self.entrada_respuesta.get().strip()
        pregunta = self.entrada_pregunta.get().strip()
        orientacion = self.orientacion.get()

        # No se modifica el arbol si falta alguno de los datos requeridos.
        if not respuesta or not pregunta or orientacion not in ("si", "no"):
            messagebox.showwarning("Informacion incompleta",
                                   "Debes escribir la respuesta, la pregunta y seleccionar SI o NO.")
            return

        if respuesta.casefold() == self.arbol.actual.texto.casefold():
            messagebox.showwarning("Respuesta repetida", "La nueva respuesta no puede ser igual a la respuesta anterior.")
            return

        if not self.arbol.aprender(respuesta, pregunta, orientacion == "si"):
            messagebox.showerror("No se pudo aprender", "El arbol no se encontraba en una respuesta final.")
            return

        # El guardado automatico es obligatorio despues de aprender.
        if not self.guardar_arbol(False):
            messagebox.showwarning("Aprendizaje realizado", "El arbol aprendio la respuesta, pero no se pudo guardar automaticamente. Usa Guardar arbol para intentarlo de nuevo.")
            self.mostrar_inicio()
            return

        self.partida_activa = False
        messagebox.showinfo("¡Nuevo conocimiento!", "Aprendi: " + respuesta + "\n\nLa nueva pregunta se agrego al arbol y los cambios se guardaron automaticamente.")
        self.mostrar_resultado("¡He aprendido algo nuevo!", "La proxima vez tendre una mejor oportunidad de acertar.\n\nMi conocimiento se guardo correctamente.", "Aprendizaje guardado")

    # ------------------------------
    # RESUMEN, ARBOL Y NAVEGACION
    # ------------------------------
    def mostrar_resultado(self, titulo, mensaje, etiqueta):
        self.limpiar()
        self.crear_encabezado(etiqueta)
        panel = self.crear_panel()
        tk.Label(panel, text=titulo, bg=COLOR_PANEL, fg=COLOR_OSCURO,
                 font=(FUENTE, 21, "bold")).pack(pady=(55, 15))
        tk.Label(panel, text=mensaje, bg=COLOR_PANEL, fg=COLOR_TEXTO,
                 font=(FUENTE, 12), justify="center").pack(pady=10)
        resumen = self.arbol.obtener_resumen()
        tk.Label(panel, text="Preguntas: " + str(resumen["preguntas"]) +
                 "     Respuestas: " + str(resumen["respuestas"]) +
                 "     Nodos: " + str(resumen["nodos"]),
                 bg=COLOR_PANEL, fg=COLOR_PRINCIPAL,
                 font=(FUENTE, 10, "bold")).pack(pady=20)
        fila = tk.Frame(panel, bg=COLOR_PANEL)
        fila.pack(pady=15)
        self.crear_boton(fila, "Nueva partida", self.iniciar_partida, True).grid(row=0, column=0, padx=8)
        self.crear_boton(fila, "Volver al inicio", self.mostrar_inicio).grid(row=0, column=1, padx=8)

    def mostrar_conocimiento(self):
        # Muestra el arbol actual de forma visual, sin opciones de edicion.
        self.limpiar()
        self.crear_encabezado("Conocimiento actual del programa")
        panel = self.crear_panel()
        resumen = self.arbol.obtener_resumen()
        tk.Label(panel, text="Mi arbol de decision", bg=COLOR_PANEL,
                 fg=COLOR_OSCURO, font=(FUENTE, 18, "bold")).pack(pady=(8, 3))
        tk.Label(panel, text="Preguntas: " + str(resumen["preguntas"]) +
                 "   |   Respuestas: " + str(resumen["respuestas"]) +
                 "   |   Nodos: " + str(resumen["nodos"]),
                 bg=COLOR_PANEL, fg=COLOR_PRINCIPAL,
                 font=(FUENTE, 9, "bold")).pack(pady=3)

        zona = tk.Frame(panel, bg="#F8FBFB", highlightthickness=1,
                        highlightbackground="#D5E5E5")
        zona.pack(fill="both", expand=True, padx=12, pady=8)
        self.canvas_arbol = tk.Canvas(zona, bg="#F8FBFB", highlightthickness=0,
                                      scrollregion=(0, 0, 1800, 1000))
        barra_y = tk.Scrollbar(zona, orient="vertical", command=self.canvas_arbol.yview)
        barra_x = tk.Scrollbar(zona, orient="horizontal", command=self.canvas_arbol.xview)
        self.canvas_arbol.configure(yscrollcommand=barra_y.set, xscrollcommand=barra_x.set)
        barra_y.pack(side="right", fill="y")
        barra_x.pack(side="bottom", fill="x")
        self.canvas_arbol.pack(side="left", fill="both", expand=True)
        self.dibujar_arbol_burbujas()

        tk.Label(panel, text="Las preguntas se muestran en azul y las respuestas finales en verde.",
                 bg=COLOR_PANEL, fg="#668087", font=(FUENTE, 8)).pack(pady=2)
        fila = tk.Frame(panel, bg=COLOR_PANEL)
        fila.pack(pady=6)
        self.crear_boton(fila, "Volver al inicio", self.mostrar_inicio).pack()

    def obtener_nodos_grafico(self):
        # Asigna una posicion horizontal a cada hoja y centra las preguntas.
        posiciones = {}
        hojas = [0]
        def contar_hojas(nodo):
            if nodo.es_hoja():
                return 1
            return contar_hojas(nodo.hijo_si) + contar_hojas(nodo.hijo_no)
        total = max(1, contar_hojas(self.arbol.raiz))
        paso = max(115, 1500 // total)
        def ubicar(nodo, profundidad, inicio):
            if nodo.es_hoja():
                x = 80 + inicio * paso
                posiciones[id(nodo)] = (x, 70 + profundidad * 125, nodo)
                return inicio + 1
            medio_si = ubicar(nodo.hijo_si, profundidad + 1, inicio)
            x_si = posiciones[id(nodo.hijo_si)][0]
            x_no_inicio = medio_si
            fin = ubicar(nodo.hijo_no, profundidad + 1, x_no_inicio)
            x_no = posiciones[id(nodo.hijo_no)][0]
            x = (x_si + x_no) / 2
            posiciones[id(nodo)] = (x, 70 + profundidad * 125, nodo)
            return fin
        ubicar(self.arbol.raiz, 0, 0)
        return posiciones

    def dibujar_arbol_burbujas(self):
        canvas = self.canvas_arbol
        canvas.delete("all")
        posiciones = self.obtener_nodos_grafico()
        # Primero se dibujan las conexiones para que queden debajo de las burbujas.
        for x, y, nodo in posiciones.values():
            if nodo.es_pregunta:
                for hijo, etiqueta, color in ((nodo.hijo_si, "SI", "#4D9875"),
                                               (nodo.hijo_no, "NO", "#C46B70")):
                    hx, hy, _ = posiciones[id(hijo)]
                    canvas.create_line(x, y + 28, hx, hy - 28, fill="#9AAEB0", width=2)
                    canvas.create_text((x + hx) / 2, (y + hy) / 2 - 8,
                                       text=etiqueta, fill=color,
                                       font=(FUENTE, 8, "bold"))
        for x, y, nodo in posiciones.values():
            color = "#DCEFF2" if nodo.es_pregunta else "#E2F1E5"
            borde = COLOR_PRINCIPAL if nodo.es_pregunta else "#6B9B75"
            oval = canvas.create_oval(x-62, y-27, x+62, y+27,
                                      fill=color, outline=borde, width=2)
            texto = nodo.texto if len(nodo.texto) <= 25 else nodo.texto[:22] + "..."
            etiqueta = canvas.create_text(x, y, text=texto, width=112,
                                          fill=COLOR_OSCURO, font=(FUENTE, 8, "bold"))
        max_x = max(pos[0] for pos in posiciones.values()) + 100
        max_y = max(pos[1] for pos in posiciones.values()) + 100
        canvas.configure(scrollregion=(0, 0, max(900, max_x), max(400, max_y)))

    def confirmar_volver(self):
        if self.partida_activa and messagebox.askyesno("Volver al inicio", "¿Quieres abandonar esta partida?"):
            self.partida_activa = False
            self.mostrar_inicio()
        elif not self.partida_activa:
            self.mostrar_inicio()


# ================================================================
# FUNCION PRINCIPAL
# Punto de entrada del programa. No requiere importar otros archivos.
# ================================================================
def main():
    ventana = tk.Tk()
    InterfazJuego(ventana)
    ventana.mainloop()


if __name__ == "__main__":
    main()
