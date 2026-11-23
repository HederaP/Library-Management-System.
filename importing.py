import pandas as pd
from sqlalchemy.orm import Session
from datetime import datetime

from database_setup import engine, Customer, Book, Order

customers = pd.read_csv("Datasets/Customers.csv")
books = pd.read_csv("Datasets/Books.csv")
orders = pd.read_csv("Datasets/Orders.csv")

#the missing values
customers = customers.astype(object).where(pd.notna(customers),None)
books = books.astype(object).where(pd.notna(books),None)
orders = orders.astype(object).where(pd.notna(orders),None)

with Session(engine) as session:

    #Importing the customers
    for i, row in customers.iterrows():
        values = row.to_dict()
        customer_id = values.get("Customer_ID")

        if customer_id is not None and session.get(Customer, int(customer_id)) is None:
            session.add(Customer(**values))

    session.commit()
    print("Customers imported successfully!")

    #Importing Books
    for i, row in books.iterrows():
        values = row.to_dict()
        book_id = values.get("Book_ID")

        if book_id is not None and session.get(Book, int(book_id)) is None:
            session.add(Book(**values))

    session.commit()
    print("Books imported successfully!")

    #Importing Orders
    for i, row in orders.iterrows():
        values = row.to_dict()
        order_id = values.get("Order_ID")

        if order_id is not None and session.get(Order, int(order_id)) is None:

            # Convert the date from text into a Python date
            if values.get("Order_Date") is not None:
                values["Order_Date"] = datetime.strptime(
                    str(values["Order_Date"]), "%Y-%m-%d"
                ).date()

            session.add(Order(**values))

    session.commit()
    print("Orders imported successfully!")

print("All CSV files imported successfully!")