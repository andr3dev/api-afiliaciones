import os
from typing import Generator, Optional, Union

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker


class DatabaseManager:
    _instance: Optional["DatabaseManager"] = None

    def __new__(cls) -> "DatabaseManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self) -> None:
        database_url = os.getenv("DATABASE_URL")
        connect_args = {}

        if database_url:
            if "sslmode=" not in database_url and ("neon.tech" in database_url or os.getenv("DB_SSLMODE", "").lower() == "require"):
                separator = "&" if "?" in database_url else "?"
                database_url = f"{database_url}{separator}sslmode=require"
        else:
            db_host = os.getenv("DB_HOST", "localhost")
            db_name = os.getenv("DB_NAME", "postgres")
            db_user = os.getenv("DB_USER", "postgres")
            db_pass = os.getenv("DB_PASS", "")
            db_port = os.getenv("DB_PORT", "5432")

            if not all([db_host, db_name, db_user, db_pass]):
                raise ValueError("Faltan variables de archivo .env para configuración DB.")

            database_url = f"postgresql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
            if os.getenv("DB_SSLMODE", "").lower() == "require":
                connect_args["sslmode"] = "require"

        self._engine = create_engine(
            database_url,
            echo=False,
            future=True,
            connect_args=connect_args,
        )
        self._session_factory = sessionmaker(
            bind=self._engine,
            autoflush=False,
            autocommit=False,
            future=True,
        )

    def get_engine(self):
        return self._engine

    def get_session(self) -> Session:
        return self._session_factory()

    def create_tables(self) -> None:
        from src import models
        Base.metadata.create_all(bind=self._engine)


Base = declarative_base()
db_manager = DatabaseManager()

def get_db() -> Generator[Session, None, None]:
    session = db_manager.get_session()
    try:
        yield session
    finally:
        session.close()
