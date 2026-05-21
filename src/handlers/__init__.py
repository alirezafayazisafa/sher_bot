# src/handlers/__init__.py
from .start_handler import StartHandler
from .random_handler import RandomHandler
from .search_handler import SearchHandler
from .poets_handler import PoetsHandler
from .poet_handler import PoetHandler
from .stats_handler import StatsHandler
from .favorite_handler import FavoriteHandler
from .faal_handler import FaalHandler

__all__ = [
    'StartHandler',
    'RandomHandler',
    'SearchHandler',
    'PoetsHandler',
    'PoetHandler',
    'StatsHandler',
    'FavoriteHandler',
    'FaalHandler'
]
