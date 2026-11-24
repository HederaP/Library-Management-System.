from sqlalchemy import create_engine, Column, Integer, String, Float, Date, ForeignKey, true
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy import Boolean

Base = declarative_base()

engine= create_engine("sqlite:///library.db")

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

Base.metadata.create_all(engine)

print("Database and tables created successfully!")
