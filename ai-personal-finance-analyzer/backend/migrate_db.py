from app import create_app
from database import db
from sqlalchemy import inspect, text
from models import User


def migrate(application=None):
    application = application or create_app()
    with application.app_context():
        # create_all only creates missing tables; it does not alter or drop existing ones.
        db.create_all()
        inspector = inspect(db.engine)
        dialect = db.engine.dialect.name
        if "user" in inspector.get_table_names():
            columns = {column["name"] for column in inspector.get_columns("user")}
            additions = {
                "role": ("VARCHAR(20) NOT NULL DEFAULT 'user'", "VARCHAR(20) NOT NULL DEFAULT 'user'"),
                "account_status": (
                    "VARCHAR(20) NOT NULL DEFAULT 'active'",
                    "VARCHAR(20) NOT NULL DEFAULT 'active'",
                ),
                "last_login_at": ("DATETIME", "TIMESTAMP"),
                "last_active_at": ("DATETIME", "TIMESTAMP"),
            }
            preparer = db.engine.dialect.identifier_preparer
            quoted_table = preparer.quote("user")
            with db.engine.begin() as connection:
                for name, definitions in additions.items():
                    if name not in columns:
                        definition = definitions[1] if dialect == "postgresql" else definitions[0]
                        quoted_column = preparer.quote(name)
                        connection.execute(text(
                            f"ALTER TABLE {quoted_table} ADD COLUMN {quoted_column} {definition}"
                        ))
        for index in User.__table__.indexes:
            index.create(bind=db.engine, checkfirst=True)
        print("Database migration completed")


if __name__ == "__main__":
    migrate()
