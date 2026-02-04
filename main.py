# principal.py - VERSIÓN CORREGIDA COMPLETA
import tkinter as tk
from tkinter import ttk, messagebox
import database
from datetime import datetime

class AnalizadorPartidasApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Analizador de partidas League of Legends V1.0")
        self.root.geometry("1200x700")

        # Conectar a la base de datos
        self.db = database.Database()

        # Estilos
        self.setup_styles()

        # Interfaz
        self.setup_ui()

        # Cargar datos
        self.cargar_jugadores()
        self.cargar_partidas_recientes()

    def setup_styles(self):
        """Configuración estilos"""
        style = ttk.Style()
        style.theme_use('clam')
    
        # Colores
        self.color_azul = "#3498db"
        self.color_rojo = "#e74c3c"
        self.color_verde = "#2ecc71"
        self.color_fondo = "#ecf0f1"
    
    def setup_ui(self):
        """Interfaz gráfica"""
        # Grid principal
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=1)

        # Panel izquierdo
        left_frame = ttk.Frame(self.root, width=200)
        left_frame.grid(row=0, column=0, sticky="nswe", padx=10, pady=10)
        left_frame.grid_propagate(False)

        ttk.Label(left_frame, text="🏆 Analizador",
                  font=("Arial", 16, "bold")).pack(pady=20)
        
        # Botones de menú
        menu_buttons = [
            ("Nueva partida", self.mostrar_nueva_partida),
            ("Jugadores", self.mostrar_jugadores),
            ("Matchups", self.mostrar_matchups),
            ("Estadísticas", self.mostrar_estadisticas),
            ("Historial", self.mostrar_historial),
            ("Configuración", self.mostrar_configuracion)
        ]
        
        for text, command in menu_buttons:
            btn = ttk.Button(left_frame, text=text, command=command, width=20)
            btn.pack(pady=5, padx=10)

        # Panel derecho
        self.content_frame = ttk.Frame(self.root)
        self.content_frame.grid(row=0, column=1, sticky="nswe", padx=10, pady=10)

        # Mostrar pantalla de inicio
        self.mostrar_inicio()

    def mostrar_inicio(self):
        """Pantalla de inicio o dashboard"""
        self.limpiar_content_frame()

        ttk.Label(self.content_frame, text="Dashboard",
                  font=("Arial", 18, "bold")).pack(pady=20)
        
        # Estadísticas rápidas
        stats_frame = ttk.LabelFrame(self.content_frame, text="Resumen", padding=20)
        stats_frame.pack(fill="x", padx=20, pady=10)

        # Consultas a la db para mostrar estadísticas
        ttk.Label(stats_frame, text="Partidas totales: 0", font=("Arial", 12)).pack(anchor="w")
        ttk.Label(stats_frame, text="Jugadores registrados: 0", font=("Arial", 12)).pack(anchor="w")
        ttk.Label(stats_frame, text="Matchups analizados: 0", font=("Arial", 12)).pack(anchor="w")

    def mostrar_nueva_partida(self):
        """Formulario para registrar nueva partida"""
        self.limpiar_content_frame()

        ttk.Label(self.content_frame, text="Registrar nueva partida",
                  font=("Arial", 18, "bold")).pack(pady=20)
        
        # Frame para datos generales de la partida
        general_frame = ttk.LabelFrame(self.content_frame, text="Información general", padding=15)
        general_frame.pack(fill="x", padx=20, pady=10)

        # Tiempo partida
        ttk.Label(general_frame, text="Duración (minutos):").grid(row=0, column=0, sticky="w", pady=5)
        self.tiempo_var = tk.StringVar()
        ttk.Entry(general_frame, textvariable=self.tiempo_var, width=10).grid(row=0, column=1, pady=5)

        # Elo promedio
        ttk.Label(general_frame, text="Elo promedio:").grid(row=1, column=0, sticky="w", pady=5)
        self.elo_var = tk.StringVar(value="Platino")
        elo_promedio_combobox = ttk.Combobox(general_frame, textvariable=self.elo_var,
                                     values=["Hierro", "Bronce", "Plata", "Oro", "Platino", 
                                             "Esmeralda", "Diamante", "Maestro", "Gran Maestro", "Retador"],
                                     width=10)
        elo_promedio_combobox.grid(row=1, column=1, pady=5)

        # Ganador
        ttk.Label(general_frame, text="Equipo ganador:").grid(row=2, column=0, sticky="w", pady=5)
        self.ganador_var = tk.StringVar(value="Azul")
        ttk.Combobox(general_frame, textvariable=self.ganador_var,
                     values=["Azul", "Rojo"], width=10).grid(row=2, column=1, pady=5)
        
        # Rol enfrentado
        ttk.Label(general_frame, text="Rol enfrentado:").grid(row=3, column=0, sticky="w", pady=5)
        self.rol_var = tk.StringVar(value="Top")
        rol_combobox = ttk.Combobox(general_frame, textvariable=self.rol_var,
                                    values=["Top", "Mid", "ADC", "Support", "Jungla"], 
                                    width=10)
        rol_combobox.grid(row=3, column=1, pady=5)
    
        # Frame para jugadores
        jugadores_frame = ttk.LabelFrame(self.content_frame, 
                                         text=f"Jugadores ({self.rol_var.get()} vs {self.rol_var.get()})",
                                         padding=15)
        jugadores_frame.pack(fill="x", padx=20, pady=20)

        # Jugador 1 (Azul)
        ttk.Label(jugadores_frame, text="Jugador Azul:", font=("Arial", 10, "bold")).grid(row=0, column=0, pady=10)
        self.setup_jugador_form(jugadores_frame, "azul", 1)

        # Separador
        ttk.Label(jugadores_frame, text="VS", font=("Arial", 10, "bold")).grid(row=0, column=1, padx=20)

        # Jugador 2 (Rojo)
        ttk.Label(jugadores_frame, text="Jugador Rojo:", font=("Arial", 10, "bold")).grid(row=0, column=2, pady=10)
        self.setup_jugador_form(jugadores_frame, "rojo", 2)
        
        # Botón para guardar
        ttk.Button(self.content_frame, text="Guardar partida",
                   command=self.guardar_partida).pack(pady=30)
        
    def setup_jugador_form(self, parent, equipo, num):
        """Crear formulario para un jugador"""
        row_start = 1

        # Nombre
        ttk.Label(parent, text="Nombre:").grid(row=row_start, column=num*2-2, sticky="w", pady=2)
        nombre_var = tk.StringVar()
        ttk.Entry(parent, textvariable=nombre_var, width=15).grid(row=row_start, column=num*2-1, pady=2)
        setattr(self, f'nombre_{equipo}_var', nombre_var)

        # Campeón
        ttk.Label(parent, text="Campeón:").grid(row=row_start+1, column=num*2-2, sticky="w", pady=2)
        campeon_var = tk.StringVar()
        ttk.Entry(parent, textvariable=campeon_var, width=15).grid(row=row_start+1, column=num*2-1, pady=2)
        setattr(self, f'campeon_{equipo}_var', campeon_var)

        # K/D/A
        ttk.Label(parent, text="K/D/A:").grid(row=row_start+2, column=num*2-2, sticky="w", pady=2)
        frame_kda = ttk.Frame(parent)
        frame_kda.grid(row=row_start+2, column=num*2-1, pady=2)

        kills_var = tk.StringVar(value="0")
        deaths_var = tk.StringVar(value="0")
        assist_var = tk.StringVar(value="0")

        ttk.Entry(frame_kda, textvariable=kills_var, width=3).pack(side="left")
        ttk.Label(frame_kda, text="/").pack(side="left")
        ttk.Entry(frame_kda, textvariable=deaths_var, width=3).pack(side="left")
        ttk.Label(frame_kda, text="/").pack(side="left")
        ttk.Entry(frame_kda, textvariable=assist_var, width=3).pack(side="left")

        setattr(self, f'kills_{equipo}_var', kills_var)
        setattr(self, f'deaths_{equipo}_var', deaths_var)
        setattr(self, f'assist_{equipo}_var', assist_var)

        # Elo (ahora Combobox con los rangos de LoL)
        ttk.Label(parent, text="Elo:").grid(row=row_start+3, column=num*2-2, sticky="w", pady=2)
        elo_var = tk.StringVar(value="Platino")
        elo_combobox = ttk.Combobox(parent, textvariable=elo_var,
                                    values=["Hierro", "Bronce", "Plata", "Oro", "Platino", 
                                            "Esmeralda", "Diamante", "Maestro", "Gran Maestro", "Retador"],
                                    width=15)
        elo_combobox.grid(row=row_start+3, column=num*2-1, pady=2)
        setattr(self, f'elo_{equipo}_var', elo_var)

        # Runas
        ttk.Label(parent, text="Runas:").grid(row=row_start+4, column=num*2-2, sticky="w", pady=2)
        runas_var = tk.StringVar()
        ttk.Entry(parent, textvariable=runas_var, width=15).grid(row=row_start+4, column=num*2-1, pady=2)
        setattr(self, f'runas_{equipo}_var', runas_var)

        # Notas del matchup (NUEVO)
        ttk.Label(parent, text="Notas:").grid(row=row_start+5, column=num*2-2, sticky="w", pady=2)
        notas_var = tk.StringVar()
        notas_entry = ttk.Entry(parent, textvariable=notas_var, width=15)
        notas_entry.grid(row=row_start+5, column=num*2-1, pady=2)
        setattr(self, f'notas_{equipo}_var', notas_var)

    def guardar_partida(self):
        """Guardar una nueva partida"""
        try:
            # Insertar partida principal (EloPartida ahora es string)
            tiempo = int(self.tiempo_var.get())
            elo_promedio = self.elo_var.get()  # Ya no se convierte a int
            ganador = self.ganador_var.get()
            rol_enfrentado = self.rol_var.get()

            id_partida = self.db.insertar_partida(tiempo, elo_promedio, ganador)
            
            # Insertar jugador azul
            id_jugador_azul = self.db.insertar_jugador(self.nombre_azul_var.get())
            datos_azul = (
                id_partida, id_jugador_azul,
                self.elo_azul_var.get(),  # Ya no int()
                rol_enfrentado,
                self.campeon_azul_var.get(), "Azul",
                int(self.kills_azul_var.get()),
                int(self.deaths_azul_var.get()),
                int(self.assist_azul_var.get()),
                self.runas_azul_var.get(),
                self.notas_azul_var.get()  # NUEVO: notas del jugador
            )
            self.db.insertar_jugador_partida(datos_azul)
            
            # Insertar jugador rojo
            id_jugador_rojo = self.db.insertar_jugador(self.nombre_rojo_var.get())
            datos_rojo = (
                id_partida, id_jugador_rojo,
                self.elo_rojo_var.get(),  # Ya no int()
                rol_enfrentado,
                self.campeon_rojo_var.get(), "Rojo",
                int(self.kills_rojo_var.get()),
                int(self.deaths_rojo_var.get()),
                int(self.assist_rojo_var.get()),
                self.runas_rojo_var.get(),
                self.notas_rojo_var.get()  # NUEVO: notas del jugador
            )
            self.db.insertar_jugador_partida(datos_rojo)

            messagebox.showinfo("Éxito", "Partida guardada correctamente")
            self.mostrar_inicio()

        except ValueError as e:
            messagebox.showerror("Error", "⚠️ Por favor ingresa valores numéricos válidos en K/D/A")
        except Exception as e:
            messagebox.showerror("Error", f"❌ Error al guardar: {str(e)}")

    def mostrar_matchups(self):
        """Análisis de matchups"""
        self.limpiar_content_frame()

        ttk.Label(self.content_frame, text="Análisis de matchups",
                  font=("Arial", 18, "bold")).pack(pady=20)
        
        # Frame para búsqueda
        search_frame = ttk.Frame(self.content_frame)
        search_frame.pack(fill="x", padx=20, pady=10)

        ttk.Label(search_frame, text="Campeón 1:").pack(side="left", padx=5)
        self.campeon1_var = tk.StringVar()
        ttk.Entry(search_frame, textvariable=self.campeon1_var, width=15).pack(side="left", padx=5)

        ttk.Label(search_frame, text="vs").pack(side="left", padx=5)

        ttk.Label(search_frame, text="Campeón 2:").pack(side="left", padx=5)
        self.campeon2_var = tk.StringVar()
        ttk.Entry(search_frame, textvariable=self.campeon2_var, width=15).pack(side="left", padx=5)

        ttk.Button(search_frame, text="Buscar matchup",
                   command=self.buscar_matchup).pack(side="left", padx=20)
        
        ttk.Button(search_frame, text="Todos los matchups",
                   command=self.mostrar_todos_matchups).pack(side="left", padx=5)
        
        # Frame para resultados
        self.resultados_frame = ttk.Frame(self.content_frame)
        self.resultados_frame.pack(fill="both", expand=True, padx=20, pady=20)

    def buscar_matchup(self):
        """Busca un matchup específico"""
        campeon1 = self.campeon1_var.get()
        campeon2 = self.campeon2_var.get()

        if not campeon1 or not campeon2:
            messagebox.showwarning("Advertencia", "Ingresa ambos campeones")
            return
        
        df = self.db.obtener_matchups(campeon1, campeon2)
        self.mostrar_resultados_matchup(df)
    
    def mostrar_todos_matchups(self):
        """Mostrar todos los matchups registrados"""
        df = self.db.obtener_matchups()
        self.mostrar_resultados_matchup(df)

    def mostrar_resultados_matchup(self, df):
        """Muestra resultados en una tabla"""
        # Limpia el frame de resultados
        for widget in self.resultados_frame.winfo_children():
            widget.destroy()
        
        if df.empty:
            ttk.Label(self.resultados_frame, text="No se encontraron matchups").pack()
            return
        
        # Crear treeview (vista de árbol o tabla)
        columns = list(df.columns)
        tree = ttk.Treeview(self.resultados_frame, columns=columns, show="headings", height=15)

        # Configurar columnas
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)

        # Insertar datos
        for index, row in df.iterrows():
            tree.insert("", "end", values=list(row))

        # Scrollbar
        scrollbar = ttk.Scrollbar(self.resultados_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def mostrar_jugadores(self):
        """Lista de todos los jugadores"""
        self.limpiar_content_frame()

        ttk.Label(self.content_frame, text="Jugadores registrados",
                  font=("Arial", 18, "bold")).pack(pady=20)
        
        # Obtener jugadores de la BD
        jugadores = self.db.obtener_jugadores()

        # Crear tabla
        columns = ("ID", "Nombre")
        tree = ttk.Treeview(self.content_frame, columns=columns, show="headings", height=20)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)

        for jugador in jugadores:
            tree.insert("", "end", values=jugador)

        tree.pack(fill="both", expand=True, padx=20, pady=10)

    def cargar_jugadores(self):
        """Carga jugadores en combobox si existen"""
        # Futura implementación
        pass

    def cargar_partidas_recientes(self):
        """Cargar partidas"""
        # Futura implementación
        pass
    
    def mostrar_estadisticas(self):
        """Estadísticas generales"""
        self.limpiar_content_frame()
        ttk.Label(self.content_frame, text="Estadísticas (próximamente)",
                  font=("Arial", 18, "bold")).pack(pady=100)
    
    def mostrar_historial(self):
        """Historial de partidas"""
        self.limpiar_content_frame()
        ttk.Label(self.content_frame, text="Historial (próximamente)",
                  font=("Arial", 18, "bold")).pack(pady=100)
        
    def mostrar_configuracion(self):
        """Configuración de la aplicación"""
        self.limpiar_content_frame()
        ttk.Label(self.content_frame, text="Configuración (próximamente)",
                  font=("Arial", 18, "bold")).pack(pady=100)
    
    def limpiar_content_frame(self):
        """Limpia el frame de contenido"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def on_closing(self):
        """Maneja el cierre de aplicación"""
        self.db.close()
        self.root.destroy()

# Ejecutar aplicación
if __name__ == "__main__":
    root = tk.Tk()
    app = AnalizadorPartidasApp(root)

    # Cierre de ventana
    root.protocol("WM_DELETE_WINDOW", app.on_closing)

    root.mainloop()