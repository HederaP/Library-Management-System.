from flask import Flask, jsonify, request, session, send_from_directory, redirect
from sqlalchemy.orm import Session
from sqlalchemy import select
from werkzeug.security import check_password_hash

from database_setup import engine, Customer, Book, Order, user_account
import os

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]

@app.route("/")
def home():
    return "Library Management System API is running!"

@app.route("/api/customers", methods =["GET"])
def get_customers():

#Restricts user/guest to look at list of customers
    if not admin_required():
        return jsonify({"message": "Access denied"}), 403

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
                "Published_Year": book.Published_Year,
                "Price": book.Price,
                "Stock": book.Stock
            })

        return jsonify(result)

@app.route("/api/orders", methods = ["GET"])
def get_orders():

    #Restricts users/guests to look at list of Orders
    if not admin_required():
        return jsonify({"message": "Access denied"}), 403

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

#The login endpoint

@app.route("/api/login", methods=["POST"])
def login():

    data = request.get_json(silent=True) or request.form

    username = data.get("username", "")
    password = data.get("password", "")

    if not username or not password:
        return jsonify({"message": "All fields are required"})

    with Session(engine) as db_session:

        account = db_session.scalar(
            select(user_account).where(
                user_account.Username == username
            )
        )

        if account is None:
            return jsonify({
                "message": "Invalid username or password"
            }), 401

        if not check_password_hash(account.Password_Hash, password):
            return jsonify({
                "message":"Invalid username or password"
            }), 401

        session.clear()
        session["user_id"] = account.User_ID

        if account.Is_Admin:
            return jsonify({
                "message": "Admin login sucessful",
                "is_admin": True
            })

        else:
            return jsonify({
                "message": "User login successful",
                "is_admin": False
            })

#Permission function, Only Admin can see all three.

def admin_required():

    user_id = session.get("user_id")

    if user_id is None:
        return False

    with Session(engine) as db_session:

        account = db_session.get(user_account, user_id)

        if account is None:
            return False

        return account.Is_Admin

#The logout endpoint
@app.route("/api/logout", methods=["POST"])
def logout():

    session.clear()

    return jsonify({"message":"Logout, success!"})

#***
#The Login page
@app.route("/login")
def login_page():
    return send_from_directory(app.root_path, "Library_register.html")

# Sign-up HTML page
@app.route("/Library_sign_up.html")
def signup_page():
    return send_from_directory(app.root_path, "Library_sign_up.html")


# Sign-up JavaScript
@app.route("/Library_sign_up.js")
def signup_script():
    return send_from_directory(app.root_path, "Library_sign_up.js")

#Login JS

@app.route("/Library_register.js")
def login_script():
    return send_from_directory(app.root_path, "Library_register.js")

#Admin dashboard

@app.route("/admin")
def admin_page():

    if not admin_required():
        return redirect("/login")

    return send_from_directory("Admin", "Library_Admin.html")

#Regular dashboard

@app.route("/dashboard")
def dashboard_page():

    if session.get("user_id") is None:
        return redirect("/login")
    
    return send_from_directory(
        "Dashboard_Trending",
        "Library_dashboard.html"
    )

#CSS
@app.route("/Library_Admin.css")
def admin_css():
    return send_from_directory("Admin", "Library_Admin.css")


@app.route("/Library_Admin.js")
def admin_js():

    if not admin_required():
        return jsonify({"message": "Access denied"}), 403

    return send_from_directory("Admin", "Library_Admin.js")


@app.route("/Library_dashboard.css")
def dashboard_css():
    return send_from_directory(
        "Dashboard_Trending",
        "Library_dashboard.css"
    )


@app.route("/Library_dashboard.js")
def dashboard_js():
    return send_from_directory(
        "Dashboard_Trending",
        "Library_dashboard.js"
    )

if __name__ == "__main__":
    app.run(debug=True)
    

        


    

