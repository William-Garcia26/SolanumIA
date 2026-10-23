from sqlalchemy import Engine, create_engine


def create_database_engine(database_url: str) -> Engine:
    """Create an engine only when persistence is explicitly enabled.

    The application startup path never calls this function.
    """
    return create_engine(database_url, pool_pre_ping=True)
