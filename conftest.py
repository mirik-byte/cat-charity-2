import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))


def pytest_configure(config):
    """Add filters for third-party warnings."""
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