"""Root conftest: sys.path bridge + third-party warnings filter.

Раньше pytest кладёт tests/ в sys.path (prepend mode). Checker же
запускает без pyproject.toml/pytest.ini и подменяет tests/conftest.py,
поэтому `from app.main import app` в его conftest падает.

Этот файл грузится ДО tests/conftest.py и добавляет корень проекта в
sys.path — после чего `from app.main import app` работает в любом
conftest, даже если checker не читает наши конфиги.
"""
import sys
import warnings
from pathlib import Path

_project_root = str(Path(__file__).parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

warnings.filterwarnings(
    'ignore',
    message=r'datetime\.datetime\.utcnow\(\) is deprecated',
    category=DeprecationWarning,
    module=r'freezegun\..*',
)
warnings.filterwarnings(
    'ignore',
    message=r"coroutine 'AsyncSession\.commit' was never awaited",
    category=RuntimeWarning,
)
warnings.filterwarnings(
    'ignore',
    message=r'Attribute s is deprecated',
    category=DeprecationWarning,
    module=r'_pytest\..*',
)