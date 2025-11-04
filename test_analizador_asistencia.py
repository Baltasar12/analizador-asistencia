import unittest
import pandas as pd
import os
from io import StringIO
from analizador_asistencia import AsistenciaProcessor
from datetime import timedelta

class TestAnalizadorAsistencia(unittest.TestCase):
    def setUp(self):
        self.processor = AsistenciaProcessor()
        self.test_files = []

    def tearDown(self):
        for f in self.test_files:
            if os.path.exists(f):
                os.remove(f)

    def test_procesar_datos_semicolon(self):
        csv_data = (
            "ID de usuario;Nombre;Fecha/Hora\n"
            "1;John Doe;2024-01-01 08:00:00\n"
            "1;John Doe;2024-01-01 17:00:00\n"
        )
        filepath = "test_semicolon.csv"
        self.test_files.append(filepath)
        with open(filepath, "w") as f:
            f.write(csv_data)

        df_procesado = self.processor.procesar_datos(filepath)

        self.assertIsNotNone(df_procesado)
        self.assertEqual(len(df_procesado), 1)
        self.assertEqual(df_procesado.iloc[0]['Nombre'], 'John Doe')
        self.assertEqual(df_procesado.iloc[0]['Horas_Trabajadas'], '09h 00m')

    def test_procesar_datos_comma(self):
        csv_data = (
            "ID de usuario,Nombre,Fecha/Hora\n"
            "2,Jane Smith,2024-01-02 09:00:00\n"
            "2,Jane Smith,2024-01-02 17:30:00\n"
        )
        filepath = "test_comma.csv"
        self.test_files.append(filepath)
        with open(filepath, "w") as f:
            f.write(csv_data)

        df_procesado = self.processor.procesar_datos(filepath)

        self.assertIsNotNone(df_procesado)
        self.assertEqual(len(df_procesado), 1)
        self.assertEqual(df_procesado.iloc[0]['Nombre'], 'Jane Smith')
        self.assertEqual(df_procesado.iloc[0]['Horas_Trabajadas'], '08h 30m')

    def test_formatear_duracion(self):
        duration1 = timedelta(hours=8, minutes=30)
        self.assertEqual(self.processor.formatear_duracion(duration1), "08h 30m")

        duration2 = timedelta(minutes=45)
        self.assertEqual(self.processor.formatear_duracion(duration2), "00h 45m")

        duration3 = timedelta(hours=5)
        self.assertEqual(self.processor.formatear_duracion(duration3), "05h 00m")

        duration4 = timedelta(seconds=0)
        self.assertEqual(self.processor.formatear_duracion(duration4), "00h 00m")

        duration5 = timedelta(hours=1, minutes=23, seconds=45)
        self.assertEqual(self.processor.formatear_duracion(duration5), "01h 23m")

    def test_calcular_resumen_horas(self):
        data = {
            'Horas_Trabajadas': ['08h 30m', '05h 15m', 'INCOMPLETO', '02h 00m']
        }
        df = pd.DataFrame(data)
        self.assertEqual(self.processor.calcular_resumen_horas(df), "15h 45m")

        data_incompleto = {
            'Horas_Trabajadas': ['INCOMPLETO', 'INCOMPLETO']
        }
        df_incompleto = pd.DataFrame(data_incompleto)
        self.assertEqual(self.processor.calcular_resumen_horas(df_incompleto), "0h 00m")

        df_empty = pd.DataFrame({'Horas_Trabajadas': []})
        self.assertEqual(self.processor.calcular_resumen_horas(df_empty), "0h 00m")

        self.assertEqual(self.processor.calcular_resumen_horas(None), "0h 00m")

if __name__ == '__main__':
    unittest.main()
