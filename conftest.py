import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
"""Глобальные фильтры warnings для pytest.

Подавляем warnings сторонних библиотек (freezegun, mixer, _pytest),
которые невозможно исправить в нашем коде.

Реализовано через pytest_configure: прямые вызовы
warnings.filterwarnings() в conftest.py перезаписываются pytest'ом,
а filterwarnings в pytest_configure добавляются к внутреннему списку
и применяются даже при `-W default` на CLI.
"""


def pytest_configure(config):
    """Добавить фильтры сторонних warnings в pytest."""
    config.addinivalue_line(
        'filterwarnings',
        (
            'ignore:datetime.datetime.utcnow\\(\\) is deprecated'
            ':DeprecationWarning:freezegun.*'
        ),
    )
    config.addinivalue_line(
        'filterwarnings',
        (
            "ignore:coroutine 'AsyncSession.commit' was never awaited"
            ':RuntimeWarning'
        ),
    )
    config.addinivalue_line(
        'filterwarnings',
        (
            'ignore:Attribute s is deprecated'
            ':DeprecationWarning:_pytest.*'
        ),
    )
