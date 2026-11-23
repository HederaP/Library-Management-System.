from flask import Flask, jsonify
from sqlalchemy.orm import Session
from sqlalchemy import select

from database_setup import engine, Customer, Book, Order

app = Flask(__name__)

@app.route("/")
def home():
    return "Library Management System API is running!"

@app.route("/api/customers", methods =["GET"])
def get_customers():

    with Session(engine) as session:
        customers = session.scalars(select(Customer)).all()

        result = []

        for customer in customers:
            result.append({
                "Customer_ID": customer.Customer_ID,
                "Name": customer.Name,
                "Email": customer.Email,
                "Phone": customer.Phone, 
                "City": customer.City,
                "Country": customer.Country
            })
        return jsonify(result)

@app.route("/api/books", methods= ["GET"])
def get_books():

    with Session(engine) as session:
        books = session.scalars(select(Book)).all()

        result = []

        for book in books:
            result.append({
                "Book_ID": book.Book_ID,
                "Title": book.Title,
                "Author": book.Author,
                "Genre": book.Genre,
                "Pubished_Year": book.Published_Year,
                "Price": book.Price,
                "Stock": book.Stock
            })

        return jsonify(result)

@app.route("/api/orders", methods = ["GET"])
def get_orders():

    with Session(engine) as session:
        orders = session.scalars(select(Order)).all()

        result= []

        for order in orders:
            result.append({
                "Order_ID": order.Order_ID,
                "Customer_ID": order.Customer_ID,
                "Book_ID": order.Book_ID,
                "Order_Date": order.Order_Date,
                "Quantity": order.Quantity,
                "Total_Amount": order.Total_Amount
            })

        return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True)
    

        


    

