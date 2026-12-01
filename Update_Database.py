from sqlalchemy import text
from database_setup import engine

with engine.begin() as connection:

    columns = connection.execute(
        text("PRAGMA table_info(books)")
    ).fetchall()

    column_names = [column[1] for column in columns]

    if "Date_Added" not in column_names:

        connection.execute(
            text(
                "ALTER TABLE books ADD COLUMN Date_Added DATE"
            )
        )

        print("Date_Added column added successfully!")

    else:
        print("Column already exists.")