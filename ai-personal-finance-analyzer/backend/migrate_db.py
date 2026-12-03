from app import create_app
from database import db
from sqlalchemy import inspect, text
from models import User


app = create_app()


def migrate():
    with app.app_context():
        db.create_all()
        inspector = inspect(db.engine)
        dialect = db.engine.dialect.name
        if "user" in inspector.get_table_names():
            columns = {column["name"] for column in inspector.get_columns("user")}
            additions = {
                "role": "VARCHAR(20) NOT NULL DEFAULT 'user'",
                "account_status": "VARCHAR(20) NOT NULL DEFAULT 'active'",
                "last_login_at": "DATETIME",
                "last_active_at": "DATETIME",
            }
            if dialect == "postgresql":
                additions["last_login_at"] = "TIMESTAMP"
                additions["last_active_at"] = "TIMESTAMP"
            for name, definition in additions.items():
                if name not in columns:
                    db.session.execute(text(f'ALTER TABLE "user" ADD COLUMN {name} {definition}'))
        db.session.commit()
        print("Database migration completed")


if __name__ == "__main__":
    migrate()
