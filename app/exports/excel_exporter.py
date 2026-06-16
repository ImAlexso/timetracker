from io import BytesIO

from app.repositories.time_entry_repository import list_time_entries


HEADERS = [
    "Fecha",
    "Hora inicio",
    "Hora fin",
    "Duración minutos",
    "Bloques 30 min",
    "Tipo actividad",
    "ID solicitud",
    "Título solicitud",
    "Proyecto código",
    "Proyecto nombre",
    "Tipo proyecto",
    "Categoría coste",
    "Subcategoría coste",
    "Driver",
    "Tag",
    "Descripción",
]


def build_time_entries_excel():
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Imputaciones"

    sheet.append(HEADERS)

    header_fill = PatternFill(fill_type="solid", fgColor="1F2937")
    header_font = Font(color="FFFFFF", bold=True)

    for cell in sheet[1]:
        cell.fill = header_fill
        cell.font = header_font

    entries = list_time_entries()

    for entry in entries:
        sheet.append([
            entry.entry_date.strftime("%Y-%m-%d"),
            entry.start_time.strftime("%H:%M"),
            entry.end_time.strftime("%H:%M"),
            entry.duration_minutes,
            entry.duration_blocks,
            entry.activity_type,
            entry.request_id or "",
            entry.request_title or "",
            entry.project.code,
            entry.project.name,
            entry.project.project_type,
            entry.category.name,
            entry.subcategory.name,
            entry.driver.name,
            entry.driver.tag,
            entry.description,
        ])

    for column_cells in sheet.columns:
        max_length = 0
        column_letter = get_column_letter(column_cells[0].column)

        for cell in column_cells:
            value = str(cell.value) if cell.value is not None else ""
            max_length = max(max_length, len(value))

        sheet.column_dimensions[column_letter].width = min(max_length + 2, 45)

    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    return output
