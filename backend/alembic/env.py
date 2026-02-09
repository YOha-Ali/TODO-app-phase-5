import os
import sys
from os.path import abspath, dirname

from sqlalchemy import create_engine
from sqlalchemy import pool

from alembic import context

# Add the project root to the Python path
sys.path.insert(0, abspath(dirname(dirname(dirname(__file__)))))

# Import your models here
from backend.src.models.user import User
from backend.src.models.task import Task
from backend.src.models.user import SQLModel # Assuming SQLModel is imported in user.py


# this is the Alembic Config object, which provides
# access to values within the .ini file in use.
config = context.config

# Interpret the config file for Python's standard logging.
# This ensures that loggers are configured correctly.
# if config.config_file_name is not None:
#    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
target_metadata = SQLModel.metadata


def run_migrations_offline():
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a database to begin with.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = os.getenv("DATABASE_URL")
    if not url:
        # Use a dummy URL for offline mode if not set, as it only needs dialect info
        url = "postgresql://user:password@localhost/test" 
    
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    url = os.getenv("DATABASE_URL")
    if not url:
        raise Exception("DATABASE_URL environment variable not set. Please set DATABASE_URL for online migrations.")

    connectable = create_engine(url)

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()