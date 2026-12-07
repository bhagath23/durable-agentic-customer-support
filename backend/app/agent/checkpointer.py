
from psycopg import Connection
from langgraph.checkpoint.postgres import PostgresSaver

from app.config import settings


# Convert SQLAlchemy URL into a psycopg-compatible URL
POSTGRES_URL = settings.DATABASE_URL.replace(
    "postgresql+psycopg://",
    "postgresql://",
    1
)


# Maintain a persistent PostgreSQL connection
connection = Connection.connect(
    POSTGRES_URL,
    autocommit=True,
    prepare_threshold=0
)


# Initialize LangGraph checkpointer
checkpointer = PostgresSaver(connection)

# Create checkpoint tables if they don't exist
checkpointer.setup()
