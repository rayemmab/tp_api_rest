from collections.abc import Generator

from sqlmodel import Session, SQLModel, create_engine

# J'utilise SQLite : la base de données est un simple fichier, rien à installer.
DATABASE_URL = "sqlite:///./refuge.db"

# check_same_thread=False : FastAPI peut traiter une requête sur un autre thread que celui qui a ouvert la connexion.
engine = create_engine(DATABASE_URL, echo=False, connect_args={"check_same_thread": False})


def create_db_and_tables() -> None:
    # Je crée les tables à partir de mes modèles (si elles n'existent pas déjà).
    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    # J'ouvre une session par requête HTTP, puis je la ferme automatiquement à la fin.
    with Session(engine) as session:
        yield session
