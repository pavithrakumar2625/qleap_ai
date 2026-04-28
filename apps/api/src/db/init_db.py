from src.db.database import Base, engine
from src.models import entities  # noqa: F401


def main() -> None:
    Base.metadata.create_all(bind=engine)
    print("QLEAP database schema initialized.")


if __name__ == "__main__":
    main()
