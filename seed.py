"""Run from the project root. Safe to run again after a successful migration."""

if __name__ == "__main__":
    from backend.database import initialize_database, engine

    initialize_database()
    print("Folio schema and catalogue ready.")
    engine.dispose()
