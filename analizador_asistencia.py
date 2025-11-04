import customtkinter as ctk
from tkinter import filedialog, ttk
import pandas as pd

class AsistenciaProcessor:
    def procesar_datos(self, filepath):
        df = None

        try:
            df_test = pd.read_csv(filepath, sep=';', encoding='utf-8-sig', nrows=1)
            if len(df_test.columns) > 1:
                df = pd.read_csv(filepath, sep=';', encoding='utf-8-sig')
        except Exception:
            pass

        if df is None:
            try:
                df_test = pd.read_csv(filepath, sep=',', encoding='utf-8-sig', nrows=1)
                if len(df_test.columns) > 1:
                    df = pd.read_csv(filepath, sep=',', encoding='utf-8-sig')
                else:
                    raise ValueError("El separador no es ';' ni ','.")
            except Exception as e:
                print(f"No se pudo determinar el separador o leer el archivo. Error: {e}")
                return None

        try:
            df = df.rename(columns={df.columns[0]: df.columns[0].replace('ï»¿', '')})
            df.columns = df.columns.str.strip()
            df['Fecha/Hora'] = pd.to_datetime(df['Fecha/Hora'])
            df['Dia_Trabajo'] = (df['Fecha/Hora'] - pd.Timedelta(hours=5)).dt.date

            jornadas = df.groupby(['ID de usuario', 'Nombre', 'Dia_Trabajo']).agg(
                Entrada=('Fecha/Hora', 'min'),
                Salida=('Fecha/Hora', 'max')
            ).reset_index()

            jornadas['Duracion'] = jornadas['Salida'] - jornadas['Entrada']
            jornadas['Horas_Trabajadas'] = jornadas.apply(
                lambda row: self.formatear_duracion(row['Duracion']) if row['Duracion'].total_seconds() > 0 else "INCOMPLETO",
                axis=1
            )

            jornadas['Dia_Trabajo'] = pd.to_datetime(jornadas['Dia_Trabajo']).dt.strftime('%Y-%m-%d')
            jornadas['Entrada'] = jornadas['Entrada'].dt.strftime('%H:%M:%S')
            jornadas['Salida'] = jornadas.apply(
                lambda row: row['Salida'].strftime('%H:%M:%S') if row['Entrada'] != row['Salida'].strftime('%H:%M:%S') else "---",
                axis=1
            )

            return jornadas

        except Exception as e:
            print(f"Error procesando el archivo después de cargarlo: {e}")
            return None

    def formatear_duracion(self, timedelta):
        total_seconds = int(timedelta.total_seconds())
        horas = total_seconds // 3600
        minutos = (total_seconds % 3600) // 60
        return f"{horas:02d}h {minutos:02d}m"

    def _horas_a_segundos(self, tiempo_str):
        partes = tiempo_str.replace('h', '').replace('m', '').split()
        horas = int(partes[0])
        minutos = int(partes[1])
        return horas * 3600 + minutos * 60

    def calcular_resumen_horas(self, dataframe):
        if dataframe is None or dataframe.empty:
            return "0h 00m"

        df_completo = dataframe[dataframe['Horas_Trabajadas'] != "INCOMPLETO"].copy()

        if df_completo.empty:
            return "0h 00m"

        df_completo['Segundos_Trabajados'] = df_completo['Horas_Trabajadas'].apply(self._horas_a_segundos)

        total_segundos = df_completo['Segundos_Trabajados'].sum()

        horas = int(total_segundos // 3600)
        minutos = int((total_segundos % 3600) // 60)

        return f"{horas}h {minutos:02d}m"

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.processor = AsistenciaProcessor()

        self.title("Analizador de Asistencia - Emprendimientos Gastronómicos SRL")
        self.geometry("1200x700")
        self.df_procesado_completo = None
        self.df_vista_actual = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=0)

        self.controles_frame = ctk.CTkFrame(self)
        self.controles_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")

        self.boton_cargar = ctk.CTkButton(self.controles_frame, text="Cargar Archivo", command=self.cargar_archivo)
        self.boton_cargar.pack(side="left", padx=10, pady=10)

        self.label_info = ctk.CTkLabel(self.controles_frame, text="Cargue un archivo para comenzar.")
        self.label_info.pack(side="left", padx=10, pady=10)

        self.label_empleado = ctk.CTkLabel(self.controles_frame, text="Empleado:")
        self.label_empleado.pack(side="left", padx=(20, 5), pady=10)
        
        self.combo_empleado = ctk.CTkComboBox(self.controles_frame, values=["Cargue un archivo primero"], state="disabled")
        self.combo_empleado.pack(side="left", padx=5, pady=10)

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
        
        self.boton_filtrar = ctk.CTkButton(self.controles_frame, text="Filtrar", command=self.aplicar_filtros)
        self.boton_filtrar.pack(side="left", padx=10, pady=10)

        self.boton_limpiar = ctk.CTkButton(self.controles_frame, text="Limpiar Filtros", command=self.limpiar_filtros)
        self.boton_limpiar.pack(side="left", padx=10, pady=10)
        
        self.label_info = ctk.CTkLabel(self.controles_frame, text="Cargue un archivo para comenzar.")
        self.label_info.pack(side="right", padx=10, pady=10)

        self.tabla_frame = ctk.CTkFrame(self)
        self.tabla_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        self.tabla_frame.grid_columnconfigure(0, weight=1)
        self.tabla_frame.grid_rowconfigure(0, weight=1)

        self.resumen_frame = ctk.CTkFrame(self)
        self.resumen_frame.grid(row=2, column=0, padx=10, pady=10, sticky="ew")

        self.label_total_horas = ctk.CTkLabel(self.resumen_frame, text="Total Horas: --", font=ctk.CTkFont(size=14, weight="bold"))
        self.label_total_horas.pack(side="left", padx=10, pady=10)

        ctk.CTkFrame(self.resumen_frame, width=2, fg_color="gray").pack(side="left", fill="y", padx=10, pady=5)

        self.boton_exportar = ctk.CTkButton(self.resumen_frame, text="Exportar a Excel", command=self.exportar_a_excel)
        self.boton_exportar.pack(side="left", padx=10, pady=10)

        self.crear_tabla()
    
    def crear_tabla(self):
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
        
        self.tabla.heading('id_usuario', text='ID Usuario')
        self.tabla.heading('nombre', text='Nombre')
        self.tabla.heading('fecha', text='Fecha')
        self.tabla.heading('entrada', text='Entrada')
        self.tabla.heading('salida', text='Salida')
        self.tabla.heading('horas_trabajadas', text='Horas Trabajadas')

        self.tabla.column('id_usuario', width=80)
        self.tabla.column('nombre', width=250)
        self.tabla.column('fecha', width=100)
        self.tabla.column('entrada', width=100)
        self.tabla.column('salida', width=100)
        self.tabla.column('horas_trabajadas', width=120)

        self.tabla.grid(row=0, column=0, sticky='nsew')
        
        scrollbar_y = ttk.Scrollbar(self.tabla_frame, orient='vertical', command=self.tabla.yview)
        scrollbar_x = ttk.Scrollbar(self.tabla_frame, orient='horizontal', command=self.tabla.xview)
        self.tabla.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        scrollbar_y.grid(row=0, column=1, sticky='ns')
        scrollbar_x.grid(row=1, column=0, sticky='ew')

    def cargar_archivo(self):
        filepath = filedialog.askopenfilename(
            filetypes=[("Archivos CSV", "*.csv"), ("Archivos de Texto", "*.txt"), ("Todos los archivos", "*.*")]
        )
        if not filepath:
            return

        self.label_info.configure(text=f"Procesando: {filepath.split('/')[-1]}...")
        self.update_idletasks()
        
        df_procesado = self.processor.procesar_datos(filepath)

        if df_procesado is not None:
            self.df_procesado_completo = df_procesado
            self.llenar_tabla(self.df_procesado_completo)
            self.popular_filtro_empleados()
            self.label_info.configure(text=f"Mostrando {len(self.df_procesado_completo)} jornadas.")
        else:
            self.label_info.configure(text="Error al procesar el archivo.")

    def llenar_tabla(self, dataframe):
        self.df_vista_actual = dataframe
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        for _, row in dataframe.iterrows():
            self.tabla.insert("", "end", values=(
                row['ID de usuario'],
                row['Nombre'],
                row['Dia_Trabajo'],
                row['Entrada'],
                row['Salida'],
                row['Horas_Trabajadas']
            ))
        self.actualizar_resumen(dataframe)

    def popular_filtro_empleados(self):
        if self.df_procesado_completo is not None:
            nombres = sorted(self.df_procesado_completo['Nombre'].unique())
            opciones_combo = ["Todos"] + nombres
            self.combo_empleado.configure(values=opciones_combo, state="normal")
            self.combo_empleado.set("Todos")

    def aplicar_filtros(self):
        if self.df_procesado_completo is None:
            self.label_info.configure(text="Error: Primero debe cargar un archivo.")
            return

        df_filtrado = self.df_procesado_completo.copy()

        nombre_seleccionado = self.combo_empleado.get()
        if nombre_seleccionado != "Todos":
            df_filtrado = df_filtrado[df_filtrado['Nombre'] == nombre_seleccionado]

        fecha_desde_str = self.entry_fecha_desde.get()
        if fecha_desde_str:
            try:
                df_filtrado['Dia_Trabajo_dt'] = pd.to_datetime(df_filtrado['Dia_Trabajo'])
                fecha_desde = pd.to_datetime(fecha_desde_str)
                df_filtrado = df_filtrado[df_filtrado['Dia_Trabajo_dt'] >= fecha_desde]
            except Exception as e:
                self.label_info.configure(text=f"Error: Formato de fecha 'Desde' incorrecto (use YYYY-MM-DD).")
                return

        fecha_hasta_str = self.entry_fecha_hasta.get()
        if fecha_hasta_str:
            try:
                if 'Dia_Trabajo_dt' not in df_filtrado.columns:
                    df_filtrado['Dia_Trabajo_dt'] = pd.to_datetime(df_filtrado['Dia_Trabajo'])
                fecha_hasta = pd.to_datetime(fecha_hasta_str)
                df_filtrado = df_filtrado[df_filtrado['Dia_Trabajo_dt'] <= fecha_hasta]
            except Exception as e:
                self.label_info.configure(text=f"Error: Formato de fecha 'Hasta' incorrecto (use YYYY-MM-DD).")
                return
        
        if 'Dia_Trabajo_dt' in df_filtrado.columns:
            df_filtrado = df_filtrado.drop(columns=['Dia_Trabajo_dt'])

        self.llenar_tabla(df_filtrado)
        self.label_info.configure(text=f"Mostrando {len(df_filtrado)} jornadas filtradas.")

    def limpiar_filtros(self):
        if self.df_procesado_completo is not None:
            self.combo_empleado.set("Todos")
            self.entry_fecha_desde.delete(0, 'end')
            self.entry_fecha_hasta.delete(0, 'end')

            self.llenar_tabla(self.df_procesado_completo)
            self.label_info.configure(text=f"Mostrando {len(self.df_procesado_completo)} jornadas.")

    def actualizar_resumen(self, dataframe):
        texto_resumen = self.processor.calcular_resumen_horas(dataframe)
        self.label_total_horas.configure(text=f"Total Horas: {texto_resumen}")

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
