import customtkinter as ctk
from tkinter import filedialog, ttk
import pandas as pd

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Analizador de Asistencia - Emprendimientos Gastronómicos SRL")
        self.geometry("1200x700")
        # Variable para almacenar el DataFrame completo una vez procesado
        self.df_procesado_completo = None
        self.df_vista_actual = None

        # --- Configuración de la cuadrícula (layout) ---
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=0) # Fila de controles, no expandir
        self.grid_rowconfigure(1, weight=1) # Fila de la tabla, expandir
        self.grid_rowconfigure(2, weight=0) # Fila de resumen, no expandir

        # --- Frame para los controles (botones y filtros) ---
        self.controles_frame = ctk.CTkFrame(self)
        self.controles_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")

        self.boton_cargar = ctk.CTkButton(self.controles_frame, text="Cargar Archivo", command=self.cargar_archivo)
        self.boton_cargar.pack(side="left", padx=10, pady=10)

        self.label_info = ctk.CTkLabel(self.controles_frame, text="Cargue un archivo para comenzar.")
        self.label_info.pack(side="left", padx=10, pady=10)

         # --- FILTROS ---
        # Filtro de Empleado
        self.label_empleado = ctk.CTkLabel(self.controles_frame, text="Empleado:")
        self.label_empleado.pack(side="left", padx=(20, 5), pady=10)
        
        self.combo_empleado = ctk.CTkComboBox(self.controles_frame, values=["Cargue un archivo primero"], state="disabled")
        self.combo_empleado.pack(side="left", padx=5, pady=10)

        # Filtro de Fecha
        self.label_fecha_desde = ctk.CTkLabel(self.controles_frame, text="Desde:")
        self.label_fecha_desde.pack(side="left", padx=(20, 5), pady=10)
        self.entry_fecha_desde = ctk.CTkEntry(self.controles_frame, placeholder_text="YYYY-MM-DD")
        self.entry_fecha_desde.pack(side="left", padx=5, pady=10)
        self.entry_fecha_desde.bind("<Return>", lambda event: self.aplicar_filtros())

        self.label_fecha_hasta = ctk.CTkLabel(self.controles_frame, text="Hasta:")
        self.label_fecha_hasta.pack(side="left", padx=(10, 5), pady=10)
        self.entry_fecha_hasta = ctk.CTkEntry(self.controles_frame, placeholder_text="YYYY-MM-DD")
        self.entry_fecha_hasta.pack(side="left", padx=5, pady=10)
        self.entry_fecha_hasta.bind("<Return>", lambda event: self.aplicar_filtros())
        
        # Botones de Acción de Filtro
        self.boton_filtrar = ctk.CTkButton(self.controles_frame, text="Filtrar", command=self.aplicar_filtros)
        self.boton_filtrar.pack(side="left", padx=10, pady=10)

        self.boton_limpiar = ctk.CTkButton(self.controles_frame, text="Limpiar Filtros", command=self.limpiar_filtros)
        self.boton_limpiar.pack(side="left", padx=10, pady=10)
        
        # Etiqueta de información al final para que no interfiera con los filtros
        self.label_info = ctk.CTkLabel(self.controles_frame, text="Cargue un archivo para comenzar.")
        self.label_info.pack(side="right", padx=10, pady=10)

        # --- Frame para la tabla de datos ---
        self.tabla_frame = ctk.CTkFrame(self)
        self.tabla_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        self.tabla_frame.grid_columnconfigure(0, weight=1)
        self.tabla_frame.grid_rowconfigure(0, weight=1)

        # --- Frame para Resúmenes y Acciones ---
        self.resumen_frame = ctk.CTkFrame(self)
        self.resumen_frame.grid(row=2, column=0, padx=10, pady=10, sticky="ew")

        self.label_total_horas = ctk.CTkLabel(self.resumen_frame, text="Total Horas: --", font=ctk.CTkFont(size=14, weight="bold"))
        self.label_total_horas.pack(side="left", padx=10, pady=10)

        # Separador visual
        ctk.CTkFrame(self.resumen_frame, width=2, fg_color="gray").pack(side="left", fill="y", padx=10, pady=5)

        self.boton_exportar = ctk.CTkButton(self.resumen_frame, text="Exportar a Excel", command=self.exportar_a_excel)
        self.boton_exportar.pack(side="left", padx=10, pady=10)

        # --- Crear la tabla (Treeview) ---
        self.crear_tabla()
    
    def crear_tabla(self):
        # Estilo para la tabla
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview",
                        background="#2b2b2b",
                        foreground="white",
                        rowheight=25,
                        fieldbackground="#2b2b2b",
                        bordercolor="#333333",
                        borderwidth=0)
        style.map('Treeview', background=[('selected', '#22559b')])
        style.configure("Treeview.Heading",
                        background="#565b5e",
                        foreground="white",
                        relief="flat")
        style.map("Treeview.Heading",
                  background=[('active', '#3484F0')])

        self.columnas = ('id_usuario', 'nombre', 'fecha', 'entrada', 'salida', 'horas_trabajadas')
        self.tabla = ttk.Treeview(self.tabla_frame, columns=self.columnas, show='headings', style="Treeview")
        
        # Definir encabezados
        self.tabla.heading('id_usuario', text='ID Usuario')
        self.tabla.heading('nombre', text='Nombre')
        self.tabla.heading('fecha', text='Fecha')
        self.tabla.heading('entrada', text='Entrada')
        self.tabla.heading('salida', text='Salida')
        self.tabla.heading('horas_trabajadas', text='Horas Trabajadas')

        # Ajustar ancho de columnas
        self.tabla.column('id_usuario', width=80)
        self.tabla.column('nombre', width=250)
        self.tabla.column('fecha', width=100)
        self.tabla.column('entrada', width=100)
        self.tabla.column('salida', width=100)
        self.tabla.column('horas_trabajadas', width=120)

        self.tabla.grid(row=0, column=0, sticky='nsew')
        
        # Scrollbars
        scrollbar_y = ttk.Scrollbar(self.tabla_frame, orient='vertical', command=self.tabla.yview)
        scrollbar_x = ttk.Scrollbar(self.tabla_frame, orient='horizontal', command=self.tabla.xview)
        self.tabla.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        scrollbar_y.grid(row=0, column=1, sticky='ns')
        scrollbar_x.grid(row=1, column=0, sticky='ew')


    def procesar_datos(self, filepath):
        df = None # Inicializamos df para asegurar que exista

        # --- INTENTO DE LECTURA AUTOMÁTICO ---
        try:
            # Intento 1: Leer con punto y coma (el formato que encontramos)
            df_test = pd.read_csv(filepath, sep=';', encoding='utf-8-sig', nrows=1) # Leemos solo la primera línea para probar
            if len(df_test.columns) > 1:
                print("Detectado separador: ';'")
                df = pd.read_csv(filepath, sep=';', encoding='utf-8-sig')
        except Exception:
            pass # Si falla, simplemente continuamos

        if df is None:
            try:
                # Intento 2: Leer con coma (el formato estándar)
                df_test = pd.read_csv(filepath, sep=',', encoding='utf-8-sig', nrows=1)
                if len(df_test.columns) > 1:
                    print("Detectado separador: ','")
                    df = pd.read_csv(filepath, sep=',', encoding='utf-8-sig')
                else:
                     raise ValueError("El separador no es ';' ni ','.")
            except Exception as e:
                print(f"No se pudo determinar el separador o leer el archivo. Error: {e}")
                self.label_info.configure(text=f"Error: Formato de archivo no soportado.")
                return None
        # --- FIN DEL INTENTO DE LECTURA ---

        try:
            # --- LIMPIEZA Y PROCESAMIENTO (el código que ya teníamos) ---
            
            # Limpiar el BOM (ï»¿) del nombre de la primera columna si existe
            df = df.rename(columns={df.columns[0]: df.columns[0].replace('ï»¿', '')})
            # Limpiar espacios en blanco de todos los nombres de las columnas
            df.columns = df.columns.str.strip()

            print("Columnas leídas correctamente:", df.columns)
            
            # Convertir la columna 'Fecha/Hora' a un objeto de fecha y hora real
            df['Fecha/Hora'] = pd.to_datetime(df['Fecha/Hora'])

            # Definir el "Día de Trabajo" para manejar turnos nocturnos
            df['Dia_Trabajo'] = (df['Fecha/Hora'] - pd.Timedelta(hours=5)).dt.date

            # Agrupar para encontrar el primer y último fichaje
            jornadas = df.groupby(['ID de usuario', 'Nombre', 'Dia_Trabajo']).agg(
                Entrada=('Fecha/Hora', 'min'),
                Salida=('Fecha/Hora', 'max')
            ).reset_index()

            # Calcular la duración y manejar registros incompletos
            jornadas['Duracion'] = jornadas['Salida'] - jornadas['Entrada']
            jornadas['Horas_Trabajadas'] = jornadas.apply(
                lambda row: self.formatear_duracion(row['Duracion']) if row['Duracion'].total_seconds() > 0 else "INCOMPLETO",
                axis=1
            )
            
            # Formatear las fechas y horas para una mejor visualización
            jornadas['Dia_Trabajo'] = pd.to_datetime(jornadas['Dia_Trabajo']).dt.strftime('%Y-%m-%d')
            jornadas['Entrada'] = jornadas['Entrada'].dt.strftime('%H:%M:%S')
            jornadas['Salida'] = jornadas.apply(
                lambda row: row['Salida'].strftime('%H:%M:%S') if row['Entrada'] != row['Salida'].strftime('%H:%M:%S') else "---",
                axis=1
            )

            return jornadas

        except Exception as e:
            print(f"Error procesando el archivo después de cargarlo: {e}")
            self.label_info.configure(text=f"Error en los datos: {e}")
            return None

    def formatear_duracion(self, timedelta):
        total_seconds = int(timedelta.total_seconds())
        horas = total_seconds // 3600
        minutos = (total_seconds % 3600) // 60
        return f"{horas:02d}h {minutos:02d}m"



    def cargar_archivo(self):
        filepath = filedialog.askopenfilename(
            filetypes=[("Archivos CSV", "*.csv"), ("Archivos de Texto", "*.txt"), ("Todos los archivos", "*.*")]
        )
        if not filepath:
            return

        self.label_info.configure(text=f"Procesando: {filepath.split('/')[-1]}...")
        self.update_idletasks()
        
        df_procesado = self.procesar_datos(filepath)

        if df_procesado is not None:
            # Guardamos el dataframe completo en la variable de la clase
            self.df_procesado_completo = df_procesado
            
            self.llenar_tabla(self.df_procesado_completo)
            self.popular_filtro_empleados() # Nueva función para llenar el ComboBox
            self.label_info.configure(text=f"Mostrando {len(self.df_procesado_completo)} jornadas.")

    def llenar_tabla(self, dataframe):
        self.df_vista_actual = dataframe # Guardamos la vista actual
        # Limpiar tabla anterior
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        # Llenar con nuevos datos
        for _, row in dataframe.iterrows():
            self.tabla.insert("", "end", values=(
                row['ID de usuario'],
                row['Nombre'],
                row['Dia_Trabajo'],
                row['Entrada'],
                row['Salida'],
                row['Horas_Trabajadas']
            ))
        # Actualizar el resumen después de llenar la tabla
        self.actualizar_resumen(dataframe)


    def popular_filtro_empleados(self):
        if self.df_procesado_completo is not None:
            # Obtenemos la lista única de nombres y la ordenamos
            nombres = sorted(self.df_procesado_completo['Nombre'].unique())
            # Añadimos la opción 'Todos' al principio
            opciones_combo = ["Todos"] + nombres
            self.combo_empleado.configure(values=opciones_combo, state="normal")
            self.combo_empleado.set("Todos")

    def aplicar_filtros(self):
        if self.df_procesado_completo is None:
            self.label_info.configure(text="Error: Primero debe cargar un archivo.")
            return

        # Hacemos una copia para no modificar el dataframe original
        df_filtrado = self.df_procesado_completo.copy()

        # 1. Filtrar por empleado
        nombre_seleccionado = self.combo_empleado.get()
        if nombre_seleccionado != "Todos":
            df_filtrado = df_filtrado[df_filtrado['Nombre'] == nombre_seleccionado]

        # 2. Filtrar por fecha de inicio
        fecha_desde_str = self.entry_fecha_desde.get()
        if fecha_desde_str:
            try:
                # Convertimos la columna de fecha del DF a datetime para poder comparar
                df_filtrado['Dia_Trabajo_dt'] = pd.to_datetime(df_filtrado['Dia_Trabajo'])
                fecha_desde = pd.to_datetime(fecha_desde_str)
                df_filtrado = df_filtrado[df_filtrado['Dia_Trabajo_dt'] >= fecha_desde]
            except Exception as e:
                self.label_info.configure(text=f"Error: Formato de fecha 'Desde' incorrecto (use YYYY-MM-DD).")
                return

        # 3. Filtrar por fecha de fin
        fecha_hasta_str = self.entry_fecha_hasta.get()
        if fecha_hasta_str:
            try:
                # Si no se hizo antes, convertimos la columna de fecha
                if 'Dia_Trabajo_dt' not in df_filtrado.columns:
                    df_filtrado['Dia_Trabajo_dt'] = pd.to_datetime(df_filtrado['Dia_Trabajo'])
                fecha_hasta = pd.to_datetime(fecha_hasta_str)
                df_filtrado = df_filtrado[df_filtrado['Dia_Trabajo_dt'] <= fecha_hasta]
            except Exception as e:
                self.label_info.configure(text=f"Error: Formato de fecha 'Hasta' incorrecto (use YYYY-MM-DD).")
                return
        
        # Eliminar la columna temporal de datetime si existe
        if 'Dia_Trabajo_dt' in df_filtrado.columns:
            df_filtrado = df_filtrado.drop(columns=['Dia_Trabajo_dt'])

        # Actualizar la tabla con los datos filtrados
        self.llenar_tabla(df_filtrado)
        self.label_info.configure(text=f"Mostrando {len(df_filtrado)} jornadas filtradas.")

    def limpiar_filtros(self):
        if self.df_procesado_completo is not None:
            # Resetear los controles de la UI
            self.combo_empleado.set("Todos")
            self.entry_fecha_desde.delete(0, 'end')
            self.entry_fecha_hasta.delete(0, 'end')

            # Volver a mostrar la tabla completa
            self.llenar_tabla(self.df_procesado_completo)
            self.label_info.configure(text=f"Mostrando {len(self.df_procesado_completo)} jornadas.")

    def actualizar_resumen(self, dataframe):
        if dataframe is None or dataframe.empty:
            self.label_total_horas.configure(text="Total Horas: 0h 0m")
            return

        # Filtramos para no sumar los registros marcados como "INCOMPLETO"
        df_completo = dataframe[dataframe['Horas_Trabajadas'] != "INCOMPLETO"].copy()

        # Convertimos la columna de horas (ej. '08h 30m') a un total de segundos
        def horas_a_segundos(tiempo_str):
            partes = tiempo_str.replace('h', '').replace('m', '').split()
            horas = int(partes[0])
            minutos = int(partes[1])
            return horas * 3600 + minutos * 60

        df_completo['Segundos_Trabajados'] = df_completo['Horas_Trabajadas'].apply(horas_a_segundos)
        
        total_segundos = df_completo['Segundos_Trabajados'].sum()
        
        # Convertimos el total de segundos de vuelta al formato Hh Mm
        horas = int(total_segundos // 3600)
        minutos = int((total_segundos % 3600) // 60)
        
        texto_resumen = f"Total Horas: {horas}h {minutos:02d}m"
        self.label_total_horas.configure(text=texto_resumen)


    def exportar_a_excel(self):
        if self.df_vista_actual is None or self.df_vista_actual.empty:
            self.label_info.configure(text="No hay datos para exportar.")
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Archivos Excel", "*.xlsx"), ("Todos los archivos", "*.*")],
            title="Guardar informe como..."
        )

        if not filepath:
            return

        try:
            # Seleccionamos y renombramos las columnas para un informe limpio
            columnas_exportar = {
                'ID de usuario': 'ID Usuario',
                'Nombre': 'Nombre Empleado',
                'Dia_Trabajo': 'Fecha',
                'Entrada': 'Hora Entrada',
                'Salida': 'Hora Salida',
                'Horas_Trabajadas': 'Total Horas'
            }
            df_exportar = self.df_vista_actual[list(columnas_exportar.keys())].rename(columns=columnas_exportar)
            
            df_exportar.to_excel(filepath, index=False, engine='openpyxl')
            self.label_info.configure(text=f"¡Informe exportado con éxito en {filepath.split('/')[-1]}!")
        except Exception as e:
            self.label_info.configure(text=f"Error al exportar: {e}")




if __name__ == "__main__":
    app = App()
    app.mainloop()