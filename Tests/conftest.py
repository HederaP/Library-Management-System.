import os
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from werkzeug.security import generate_password_hash

# Configure the environment before importing the application.
os.environ["SECRET_KEY"] = "testing-secret-key"
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

import App

from database_setup import (
    Base,
    Customer,
    Book,
    user_account
)


# Create a separate database for each integration test.
@pytest.fixture
def test_engine(tmp_path, monkeypatch):

    database_path = tmp_path / "test_library.db"

    engine = create_engine(
        f"sqlite:///{database_path.as_posix()}"
    )

    Base.metadata.create_all(engine)

    # Replace the application's engine during testing.
    monkeypatch.setattr(App, "engine", engine)

    yield engine

    engine.dispose()


# Prepare sample data and the Flask testing client.
@pytest.fixture
def client(test_engine):

    App.app.config["TESTING"] = True

    with Session(test_engine) as db:

        customer = Customer(
            Customer_ID=1,
            Name="Test Customer",
            Email="user@example.com",
            Phone="000000000",
            City="Tirana",
            Country="Albania"
        )

        db.add(customer)
        db.flush()

        user = user_account(
            User_ID=1,
            Customer_ID=1,
            Username="testuser",
            Email="user@example.com",
            Password_Hash=generate_password_hash(
                "TestPassword123"
            ),
            Is_Admin=False
        )

        admin = user_account(
            User_ID=2,
            Username="testadmin",
            Email="admin@example.com",
            Password_Hash=generate_password_hash(
                "AdminPassword123"
            ),
            Is_Admin=True
        )

        book = Book(
            Book_ID=1,
            Title="Test Book",
            Author="Test Author",
            Genre="Fantasy",
            Published_Year=2025,
            Price=15.00,
            Stock=10
        )

        db.add_all([user, admin, book])
        db.commit()

    with App.app.test_client() as client:

        yield client