"""Формирование Excel-отчёта и выгрузка на Яндекс.Диск."""
from datetime import datetime, timedelta
from io import BytesIO

import xlsxwriter

from app.core.config import settings
from app.core.yandex_client import YandexDiskClient
from app.crud.charity_project import _completion_seconds
from app.models.charity_project import CharityProject

REPORT_TITLE = 'Отчёт по скорости сбора проектов от {date}'
COLUMN_HEADERS = ('Название проекта', 'Время сбора', 'Описание')
TOTAL_ROW_TEMPLATE = 'Всего проектов: {count}'
COLUMN_WIDTHS = (30, 20, 60)
HEADER_BG_COLOR = '#D9E1F2'
SECONDS_IN_DAY = 86400
SECONDS_IN_HOUR = 3600
SECONDS_IN_MINUTE = 60


def format_time_delta(delta: timedelta) -> str:
    """'X дн. Y ч.' при наличии дней, иначе 'Y ч. Z мин.'."""
    total_seconds = int(delta.total_seconds())
    days, remainder = divmod(total_seconds, SECONDS_IN_DAY)
    hours, remainder = divmod(remainder, SECONDS_IN_HOUR)
    minutes = remainder // SECONDS_IN_MINUTE
    if days > 0:
        return f'{days} дн. {hours} ч.'
    return f'{hours} ч. {minutes} мин.'


def _completion_delta(project: CharityProject) -> timedelta:
    return timedelta(seconds=_completion_seconds(project))


def _build_workbook(projects: list[CharityProject]) -> bytes:
    """Собрать xlsx в памяти и вернуть байты."""
    output = BytesIO()
    workbook = xlsxwriter.Workbook(output)
    worksheet = workbook.add_worksheet('Report')

    header_fmt = workbook.add_format({
        'bold': True,
        'bg_color': HEADER_BG_COLOR,
        'border': 1,
        'align': 'center',
        'valign': 'vcenter',
    })
    data_fmt = workbook.add_format({'border': 1, 'valign': 'top'})
    total_fmt = workbook.add_format({'bold': True, 'border': 1})

    for index, width in enumerate(COLUMN_WIDTHS):
        worksheet.set_column(index, index, width)

    today = datetime.now().strftime(settings.report_format)
    worksheet.merge_range(
        0, 0, 0, len(COLUMN_HEADERS) - 1,
        REPORT_TITLE.format(date=today),
        header_fmt,
    )

    for col, header in enumerate(COLUMN_HEADERS):
        worksheet.write(1, col, header, header_fmt)

    row = 2
    for project in projects:
        worksheet.write(row, 0, project.name, data_fmt)
        worksheet.write(
            row, 1, format_time_delta(_completion_delta(project)), data_fmt
        )
        worksheet.write(row, 2, project.description, data_fmt)
        row += 1

    worksheet.merge_range(
        row, 0, row, len(COLUMN_HEADERS) - 1,
        TOTAL_ROW_TEMPLATE.format(count=len(projects)),
        total_fmt,
    )

    workbook.close()
    output.seek(0)
    return output.read()


async def create_simple_report(
    projects: list[CharityProject],
    client: YandexDiskClient,
) -> str:
    """Создать отчёт, загрузить на Диск, вернуть публичную ссылку."""
    today = datetime.now().strftime(settings.report_format)
    filename = f'QRKot_report_{today}.xlsx'

    upload_url, file_path = await client.create_excel_file(filename)
    content = _build_workbook(projects)
    await client.upload_file(upload_url, content)
    return await client.publish_file(file_path)
