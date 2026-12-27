from .connection import engine, db
from .base import Base


def initialize_database():
    from .upgrade import initialize

    initialize(engine)
