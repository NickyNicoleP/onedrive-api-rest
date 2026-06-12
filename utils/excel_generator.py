import io
from openpyxl import Workbook

def create_simple_excel(data: dict) -> bytes:
    """
    Crea un archivo Excel simple a partir de un diccionario.
    Ejemplo de data: {"Nombre": "Juan", "Edad": 30, "Ciudad": "Lima"}
    Los datos se escriben en dos columnas: Clave, Valor.
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "Reporte"

    # Encabezados
    ws["A1"] = "Clave"
    ws["B1"] = "Valor"

    # Escribir filas
    row = 2
    for key, value in data.items():
        ws[f"A{row}"] = str(key)
        ws[f"B{row}"] = str(value)
        row += 1

    # Guardar en bytes
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return output.getvalue()