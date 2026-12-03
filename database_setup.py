from sqlalchemy import create_engine, Column, Integer, String, Float, Date, ForeignKey, true, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy import Boolean, Date
from datetime import date
import os


Base = declarative_base()

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "sqlite:///library.db"
)

engine = create_engine(DATABASE_URL)

class Customer(Base):
    __tablename__ = "customers"

#Customer_ID,Name,Email,Phone,City,Country
    Customer_ID = Column(Integer, primary_key=True)
    Name = Column(String(50), nullable=False)
    Email = Column(String(255), unique=True, nullable=False)
    Phone = Column(String(20), nullable=False)
    City = Column(String(50))
    Country = Column(String(50))


class Book(Base):
    __tablename__ = "books"

#Book_ID,Title,Author,Genre,Published_Year,Price,Stock
    Book_ID = Column(Integer, primary_key=True)
    Title = Column(String(100), nullable=False)
    Author = Column(String(50), nullable=False)
    Genre = Column(String(50))
    Published_Year = Column(Integer)
    Price = Column(Float, nullable=False)
    Stock = Column(Integer, nullable=False)
    Date_Added = Column(Date, default=date.today)

class Order(Base):
    __tablename__ = "orders"

#Order_ID,Customer_ID,Book_ID,Order_Date,Quantity,Total_Amount
    Order_ID = Column(Integer, primary_key=True)
    Customer_ID = Column(Integer, ForeignKey("customers.Customer_ID"), nullable=False)
    Book_ID = Column(Integer, ForeignKey("books.Book_ID"), nullable=False)
    Order_Date = Column(Date, nullable=False)
    Quantity = Column(Integer, nullable=False)
    Total_Amount = Column(Float, nullable=False)

class user_account(Base):
    __tablename__ = "user_accounts"

    User_ID = Column(Integer, primary_key=True)

    Customer_ID = Column(
        Integer,
        ForeignKey("customers.Customer_ID"),
        nullable=True,
        unique=True
    )

    Username = Column(String(50), unique=True, nullable=False)
    Password_Hash = Column(String(255), nullable=False)
    Email = Column(String(30), unique=True, nullable=False)
    Is_Admin = Column(Boolean, nullable=False, default=False)


class ReadingList(Base):
    __tablename__ = "reading_list"

    Reading_ID = Column(Integer, primary_key=True)

    Customer_ID = Column(
        Integer,
        ForeignKey("customers.Customer_ID"),
        nullable=False
    )

    Book_ID = Column(
        Integer,
        ForeignKey("books.Book_ID"),
        nullable=False
    )

    Reading_Progress = Column(
        Integer,
        default=0,
        nullable=False
    )

    Date_Added = Column(
        Date,
        default=date.today,
        nullable=False
    )

    __table_args__ = (
        UniqueConstraint("Customer_ID", "Book_ID"),
        CheckConstraint(
            "Reading_Progress BETWEEN 0 AND 100"
        ),
    )

    customer = relationship("Customer")
    book = relationship("Book")

    @property
    def Reading_Status(self):

        if self.Reading_Progress == 0:
            return "Not Started"

        elif self.Reading_Progress == 100:
            return "Finished"

        else:
            return "Reading It"

Base.metadata.create_all(engine)

print("Database and tables created successfully!")
