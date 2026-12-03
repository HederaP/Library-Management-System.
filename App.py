#Imports

from flask import Flask, jsonify, request, session, send_from_directory, redirect
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash
from database_setup import engine, Customer, Book, Order, user_account, ReadingList
from datetime import date, timedelta
from math import isfinite

from AI_query_agent import process_question
from ollama import ResponseError
from httpx import RequestError
from sqlalchemy.exc import SQLAlchemyError

import os

#Application configuration

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]

#==========================================================
#Authentication helpers.
#========================================================   

#Get the current logged-in customer
def get_current_customer(db):

    user_id = session.get("user_id")

    if user_id is None:
        return None

    account = db.get(user_account, user_id)

    if account is None or account.Is_Admin:
        return None

    return db.get(Customer, account.Customer_ID)


#Admin required decorator to restrict access to admin users only
def admin_required():

    user_id = session.get("user_id")

    if user_id is None:
        return False

    with Session(engine) as db_session:

        account = db_session.get(user_account, user_id)

        if account is None:
            return False

        return account.Is_Admin

#==========================================================
# AUTHENTICATION ENDPOINTS
#==========================================================

#Login
@app.route("/api/login", methods=["POST"])
def login():

    data = request.get_json(silent=True) or request.form

    username = data.get("username", "").strip()
    password = data.get("password", "")

    if not username or not password:
        return jsonify({
            "message": "All fields are required"
        }),400

    with Session(engine) as db_session:

        account = db_session.scalar(
            select(user_account).where(
                user_account.Username == username
            )
        )
        if account is None:
            account = db_session.scalar(
                select(user_account).where(
                    func.lower(user_account.Email)==username.lower()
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

        #Redirect if the browser submits a normal HTML form
        if not request.is_json:

            if account.Is_Admin:
                return redirect("/admin", code=303)

            return redirect("/dashboard", code=303)
        
        #Return JSON if JS submits the request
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

#Register.
@app.route("/api/register", methods =["POST"])
def register():
    data = request.get_json(silent=True) or request.form

    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    phone = data.get("phone", "").strip()
    city = data.get("city", "").strip()
    country = data.get("country", "").strip()

    #all fields must be filled
    if not name or not email or not password or not phone:
        return jsonify({
            "message":"Please, fill all your fields!"
        }), 400

    #Validate the email
    if "@" not in email or len(email)>50:
        return jsonify ({
            "message": "The email is not correct"
        }), 400

    #Validate password
    if len(password)<8:
        return jsonify({
            "message": "Password must be at least 8 characters"
        }), 400

    with Session(engine) as db_session:

        #Check if the account already exist
        existing_user = db_session.scalar(
            select(user_account).where(
                (func.lower(user_account.Email)== email) |
                (func.lower(user_account.Username)== email)
            )
        )
        if existing_user is not None:
            return jsonify({
                "message": "This user already exists."
            }), 409

        #Check if the customer already exists
        existing_customer = db_session.scalar(
            select(Customer).where(
                func.lower(Customer.Email) == email
            )
        )
        if existing_customer is not None:
            return  jsonify({
                "message": "This customer already exists."
            }), 409

        try:

            new_customer = Customer(
                Name=name,
                Email=email,
                Phone=phone,
                City=city,
                Country=country
            )
            db_session.add(new_customer)
            db_session.flush()

            
            # Create the login account
            new_account = user_account(
                Customer_ID=new_customer.Customer_ID,
                Username=email,
                Email=email,
                Password_Hash=generate_password_hash(password),
                Is_Admin=False
            )

            db_session.add(new_account)
            db_session.commit()

            return jsonify({
                "message": "Sign-up successful! You can now log in."
            }), 201

        except IntegrityError:
            db_session.rollback()

            return jsonify({
                "message": "Account could not be created."
            }), 409


#Logout.
@app.route("/api/logout", methods=["POST"])
def logout():

    session.clear()

    return jsonify({"message":"Logout, success!"})

#===========================================================
# PAGE AND STATIC FILES ROUTES
#=========================================================

#Home.
@app.route("/")
def home():
    return "Library Management System API is running!"

#The Login page
@app.route("/login")
def login_page():
    return send_from_directory(app.root_path, "Library_register.html")

#Login JS
@app.route("/Library_register.js")
def login_script():
    return send_from_directory(app.root_path, "Library_register.js")

# Serve login page stylesheet
@app.route("/Library_register.css")
def login_css():
    return send_from_directory(
        app.root_path,
        "Library_register.css"
    )

# Serve application images
@app.route("/Images/<path:filename>")
def image_files(filename):
    return send_from_directory(
        "Images",
        filename
    )

# Sign-up HTML page
@app.route("/Library_sign_up.html")
def signup_page():
    return send_from_directory(app.root_path, "Library_sign_up.html")

# Sign-up JavaScript
@app.route("/Library_sign_up.js")
def signup_script():
    return send_from_directory(app.root_path, "Library_sign_up.js")


#Admin dashboard page
@app.route("/admin")
def admin_page():

    if not admin_required():
        return redirect("/login")

    return send_from_directory("Admin", "Library_Admin.html")

#Admin CSS
@app.route("/Library_Admin.css")
def admin_css():
    return send_from_directory("Admin", "Library_Admin.css")


#Admin JS
@app.route("/Library_Admin.js")
def admin_js():

    if not admin_required():
        return jsonify({"message": "Access denied"}), 403

    return send_from_directory("Admin", "Library_Admin.js")


#Regular dashboard
@app.route("/dashboard")
def dashboard_page():

    if session.get("user_id") is None:
        return redirect("/login")
    
    return send_from_directory(
        "Dashboard_Trending",
        "Library_dashboard.html"
    )

#Dashboard CSS
@app.route("/Library_dashboard.css")
def dashboard_css():
    return send_from_directory(
        "Dashboard_Trending",
        "Library_dashboard.css"
    )

#Dashboard JS
@app.route("/Library_dashboard.js")
def dashboard_js():
    return send_from_directory(
        "Dashboard_Trending",
        "Library_dashboard.js"
    )

#My Books page
@app.route("/my-books")
def my_books_page():

    if session.get("user_id") is None:
        return redirect("/login")

    return send_from_directory(
        "My_Books",
        "My_Books.html"
    )

#The page with the Book adding
@app.route("/add-books")
def add_books_page():

    if session.get("user_id") is None:
        return redirect("/login")

    return send_from_directory(
        "My_Books",
        "Add_Books.html"
    )

#My books files
@app.route("/My_Books/<path:filename>")
def my_books_files(filename):

    return send_from_directory(
        "My_Books",
        filename
    )

# ============================================================
# GENRE PAGE
# ============================================================

@app.route("/genres")
def genres_page():
    if session.get("user_id") is None:
        return redirect("/login")

    return send_from_directory(
        "Genres", "Library_genres.html"
    )


@app.route("/Genres/<path:filename>")
def genres_files(filename):
    return send_from_directory("Genres", filename)

#============================================================
# BOOK MANAGEMENT.
#===========================================================

#Read books (GET) - Admin and Users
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


#Create a book, Admin only (POST)
@app.route("/api/books", methods =["POST"])
def create_book():

    if not admin_required():
        return jsonify({
            "error": "Access denied"
        }), 403

    with Session(engine) as db:

        user_id = session.get("user_id")

        if user_id is None:
            return jsonify({
                "error": "Unauthorized"
            }), 403

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "error":"Invalid data"
            }), 400

        title = data.get("Title")
        author = data.get("Author")
        genre = data.get("Genre")
        year = data.get("Published_Year")
        price = data.get("Price")
        stock = data.get("Stock")

    #Validate text values
        if not all(
            isinstance(value, str) and value.strip()
            for value in [title, author, genre]
        ):
            return jsonify({
                "error":"Missing book information"
            }), 400

    #Validate numerical values
        if( 
            type(year) is not int or
            type(price) not in (int, float) or
            type(stock) is not int
        ):
            return jsonify({
                "error": "Invalid numerical values"
            }), 400

        if year < 1 or not isfinite(price) or price < 0 or stock < 0:
            return jsonify({
                "error": "Invalid book information"
            }), 400

    #Create the book
        new_book = Book(
            Title=title.strip(),
            Author=author.strip(),
            Genre=genre.strip(),
            Published_Year=year,
            Price=price,
            Stock=stock
        )

        db.add(new_book)

        db.commit()

        return jsonify({
            "message": "Book created successfully",
            "Book_ID": new_book.Book_ID
        }), 201

# Update books -PATCH (Admin only)
@app.route("/api/books/<int:book_id>", methods=["PATCH"])
def update_book(book_id):

    if not admin_required():
        return jsonify({
            "error":"Access denied"
        }), 403

    with Session(engine) as db:

        book = db.get(Book, book_id)

        if book is None:
            return jsonify({
                "error":"Book not found"
            }), 404

        data = request.get_json(silent=True)

        if not isinstance(data, dict) or not data:
            return jsonify({
                "error":"Invalid data"
            }), 400

        allowed_fields = [
            "Title",
            "Author",
            "Genre",
            "Published_Year",
            "Price",
            "Stock"
        ]

        for field, value in data.items():

            if field not in allowed_fields:
                return jsonify({
                    "error": "Invalid field"
                }), 400

            if field in ["Title", "Author", "Genre"]:

                if not isinstance(value, str) or not value.strip():
                    return jsonify({
                        "error": "Invalid text"
                    }), 400

                value = value.strip()

            elif field == "Published_Year":

                if type(value) is not int or value < 1:
                    return jsonify({
                        "error": "Invalid year"
                    }), 400

            elif field == "Price":

                if (
                    type(value) not in (int, float)
                    or not isfinite(value)
                    or value <0
                ):
                    return jsonify({
                        "error": "Invalid price"
                    }), 400
            
            elif field == "Stock":

                if type(value) is not int or value < 0:
                    return jsonify({"error": "Invalid stock"}), 400

            setattr(book, field, value)

        try:
            db.commit()
    
        except IntegrityError:
            db.rollback()
            return jsonify({
                "error": "Unavle to update book"
            }), 409

        return jsonify({
            "message":"Book updated successfully"
        }), 200

#DELETE Books - Admin only
@app.route("/api/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):

    if not admin_required():
        return jsonify({
            "error": "Access denied"
        }), 403

    with Session(engine) as db:

        book = db.get(Book, book_id)

        if book is None:
            return jsonify({
                "error": "Book not found"
            }), 404

        existing_order = db.query(Order).filter_by(
            Book_ID=book_id
        ).first()

        existing_reading = db.query(ReadingList).filter_by(
            Book_ID = book_id
        ).first()

        if existing_order or existing_reading:        
            return jsonify({
                "error": "Book is associated with existing records"
            }), 409

        try:
            db.delete(book)
            db.commit()

        except IntegrityError:
            db.rollback()

            return jsonify({
                "error":"Unable to delete book"
            }), 409

        return jsonify({
            "message": "Book deleted successfully"
        }), 200

#============================================================
# CUSTOMER MANAGEMENT.
#===========================================================

#Read customers (GET) - Admin only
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

#create a customer
@app.route("/api/customers", methods=["POST"])
def create_customer():

    if not admin_required():
        return jsonify({
            "error": "Access denied"
        }), 403

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid data"
        }), 400

    name = data.get("Name")
    email = data.get("Email")
    phone = data.get("Phone", "")
    city = data.get("City", "")
    country = data.get("Country", "")

    if not isinstance(name, str) or not name.strip():
        return jsonify({
            "error": "Name is required"
        }), 400

    if not isinstance(email, str) or "@" not in email:
        return jsonify({
            "error": "Invalid email"
        }), 400

    if not all(isinstance(value, str) for value in
               [phone, city, country]):
        return jsonify({
            "error": "Invalid customer information"
        }), 400

    email = email.strip().lower()

    with Session(engine) as db:

        existing_customer = db.query(Customer).filter(
            func.lower(Customer.Email) == email
        ).first()

        if existing_customer:
            return jsonify({"error": "Email already exists"}), 409

        new_customer = Customer(
            Name=name.strip(),
            Email=email,
            Phone=phone.strip(),
            City=city.strip(),
            Country=country.strip()
        )
        try:

            db.add(new_customer)
            db.commit()

        except IntegrityError:

            db.rollback()
            return jsonify({
                "error": "Unable to create customer"
            }), 409

        return jsonify({
            "message": "Customer created successfully",
            "Customer_ID": new_customer.Customer_ID
        }), 201

#Update customer
@app.route("/api/customers/<int:customer_id>", methods=["PATCH"])
def update_customer(customer_id):

    if not admin_required():
        return jsonify({"error": "Access denied"}), 403

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Invalid data"}), 400

    allowed_fields = [
        "Name",
        "Email",
        "Phone",
        "City",
        "Country"
    ]

    with Session(engine) as db:

        customer = db.get(Customer, customer_id)

        if customer is None:
            return jsonify({"error": "Customer not found"}), 404

        for field, value in data.items():

            if field not in allowed_fields:
                return jsonify({
                    "error": "Invalid field: " + field
                }), 400

            if not isinstance(value, str):
                return jsonify({"error": "Invalid value"}), 400

            value = value.strip()

            if field in ["Name", "Email"] and not value:
                return jsonify({
                    "error": field + " is required"
                }), 400

            if field == "Email":

                value = value.lower()

                if "@" not in value:
                    return jsonify({"error": "Invalid email"}), 400

                existing_customer = db.query(Customer).filter(
                    func.lower(Customer.Email) == value,
                    Customer.Customer_ID != customer_id
                ).first()

                if existing_customer:
                    return jsonify({
                        "error": "Email already exists"
                    }), 409

                account = db.query(user_account).filter_by(
                    Customer_ID=customer_id
                ).first()

                if account and value != customer.Email:

                    return jsonify({
                        "error": "Cannot change email of a linked account"
                    }), 409

            setattr(customer, field, value)

        try:

            db.commit()

        except IntegrityError:

            db.rollback()

            return jsonify({
                "error": "Unable to update customer"
            }), 409

        return jsonify({
            "message": "Customer updated successfully"
        }), 200

#Deleting customer
@app.route("/api/customers/<int:customer_id>", methods=["DELETE"])
def delete_customer(customer_id):

    if not admin_required():
        return jsonify({"error": "Access denied"}), 403

    with Session(engine) as db:

        customer = db.get(Customer, customer_id)

        if customer is None:
            return jsonify({"error": "Customer not found"}), 404

        # Check existing orders

        existing_order = db.query(Order).filter_by(
            Customer_ID=customer_id
        ).first()

        if existing_order:

            return jsonify({
                "error": "Cannot delete customer with existing orders"
            }), 409

        # Check personal reading list
        existing_reading = db.query(ReadingList).filter_by(
            Customer_ID=customer_id
        ).first()

        if existing_reading:

            return jsonify({
                "error": "Cannot delete customer with saved books"
            }), 409

        # Check login account

        existing_account = db.query(user_account).filter_by(
            Customer_ID=customer_id
        ).first()

        if existing_account:

            return jsonify({
                "error": "Cannot delete customer with a linked account"
            }), 409

        try:

            db.delete(customer)
            db.commit()

        except IntegrityError:

            db.rollback()

            return jsonify({
                "error": "Unable to delete customer"
            }), 409

        return jsonify({
            "message": "Customer deleted successfully"
        }), 200

#============================================================
#ORDER MANAGEMENT.
#==========================================================

# Read orders (GET) - Admin only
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


#Create Order (POST) - Admin only
@app.route("/api/orders", methods=["POST"])
def create_order():

    if not admin_required():
        return jsonify({
            "error": "Access denied"
        }), 403

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid data"
        }), 400

    customer_id = data.get("Customer_ID")
    book_id = data.get("Book_ID")
    quantity = data.get("Quantity")

    if (
        type(customer_id) is not int or
        type(book_id) is not int or
        type(quantity) is not int
    ):
        return jsonify({
            "error": "Invalid numerical values"
        }), 400

    if customer_id < 1 or book_id < 1 or quantity < 1:
        return jsonify({
            "error": "Invalid order information"
        }), 400

    with Session(engine) as db:

        customer = db.get(Customer, customer_id)

        if customer is None:
            return jsonify({
                "error": "Customer not found"
            }), 404

        book = db.get(Book, book_id)

        if book is None:
            return jsonify({
                "error": "Book not found"
            }), 404

        if quantity > book.Stock:
            return jsonify({
                "error": "Not enough books in stock"
            }), 409

        total_amount = round(
            float(book.Price) * quantity, 2
        )

        new_order = Order(
            Customer_ID=customer_id,
            Book_ID=book_id,
            Order_Date=date.today(),
            Quantity=quantity,
            Total_Amount=total_amount
        )

        book.Stock -= quantity

        try:
            db.add(new_order)
            db.commit()

        except IntegrityError:
            db.rollback()

            return jsonify({
                "error": "Unable to create order"
            }), 409

        return jsonify({
            "message": "Order created successfully",
            "Order_ID": new_order.Order_ID
        }), 201

# Update an order (PATCH) - Admin only
@app.route("/api/orders/<int:order_id>", methods=["PATCH"])
def update_order(order_id):

    if not admin_required():
        return jsonify({
            "error": "Access denied"
        }), 403

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid data"
        }), 400

    if set(data.keys()) != {"Quantity"}:
        return jsonify({
            "error": "Only quantity can be updated"
        }), 400

    new_quantity = data.get("Quantity")

    if type(new_quantity) is not int or new_quantity < 1:
        return jsonify({
            "error": "Invalid quantity"
        }), 400

    with Session(engine) as db:

        order = db.get(Order, order_id)

        if order is None:
            return jsonify({
                "error": "Order not found"
            }), 404

        book = db.get(Book, order.Book_ID)

        if book is None:
            return jsonify({
                "error": "Book not found"
            }), 404

        old_quantity = order.Quantity

        if old_quantity < 1:
            return jsonify({
                "error": "Invalid existing order"
            }), 409

        difference = new_quantity - old_quantity

        if difference > book.Stock:
            return jsonify({
                "error": "Not enough books in stock"
            }), 409

        unit_price = (
            float(order.Total_Amount) / old_quantity
        )

        book.Stock -= difference

        order.Quantity = new_quantity

        order.Total_Amount = round(
            unit_price * new_quantity, 2
        )

        try:
            db.commit()

        except IntegrityError:

            db.rollback()

            return jsonify({
                "error": "Unable to update order"
            }), 409

        return jsonify({
            "message": "Order updated successfully"
        }), 200

# Delete an order (DELETE) - Admin 
@app.route("/api/orders/<int:order_id>", methods=["DELETE"])
def delete_order(order_id):

    if not admin_required():
        return jsonify({
            "error": "Access denied"
        }), 403

    with Session(engine) as db:

        order = db.get(Order, order_id)

        if order is None:
            return jsonify({
                "error": "Order not found"
            }), 404

        book = db.get(Book, order.Book_ID)

        if book is None:
            return jsonify({
                "error": "Associated book not found"
            }), 404

        if order.Quantity < 1:
            return jsonify({
                "error": "Invalid order quantity"
            }), 409

        book.Stock += order.Quantity

        try:

            db.delete(order)
            db.commit()

        except IntegrityError:

            db.rollback()

            return jsonify({
                "error": "Unable to delete order"
            }), 409

        return jsonify({
            "message": "Order deleted successfully"
        }), 200

#============================================================
# READING LIST MANAGEMENT.
#===========================================================

#Read the user's reading list (GET)
@app.route("/api/my-books", methods=["GET"])
def get_my_books():

    with Session(engine) as db:

        customer = get_current_customer(db)

        if customer is None:
            return jsonify({"error": "Unauthorized"}), 401

        reading_list = db.query(ReadingList).filter_by(
            Customer_ID=customer.Customer_ID
        ).all()

        books = []

        for item in reading_list:

            book = db.get(Book, item.Book_ID)

            if book is None:
                continue

            books.append({
                "Reading_ID": item.Reading_ID,
                "Book_ID": book.Book_ID,
                "Title": book.Title,
                "Author": book.Author,
                "Genre": book.Genre,
                "Published_Year": book.Published_Year,
                "Price": float(book.Price),
                "Reading_Progress": item.Reading_Progress,
                "Reading_Status": item.Reading_Status
            })

        books.sort(key=lambda book: book["Title"].lower())

        return jsonify(books)

#Add the selected books (POST)
@app.route("/api/my-books", methods=["POST"])
def add_my_books():

    data = request.get_json(silent=True) or {}
    book_ids = data.get("Book_IDs", [])

    if not isinstance(book_ids, list) or not book_ids:
        return jsonify({"error": "No books selected"}), 400

    if any(type(book_id) is not int for book_id in book_ids):
        return jsonify({"error": "Invalid book IDs"}), 400

    with Session(engine) as db:

        customer = get_current_customer(db)

        if customer is None:
            return jsonify({"error": "Unauthorized"}), 401

        added = 0

        for book_id in set(book_ids):

            book = db.get(Book, book_id)

            if book is None:
                continue

            existing = db.query(ReadingList).filter_by(
                Customer_ID=customer.Customer_ID,
                Book_ID=book_id
            ).first()

            if existing is None:

                new_book = ReadingList(
                    Customer_ID=customer.Customer_ID,
                    Book_ID=book_id,
                    Reading_Progress=0
                )

                db.add(new_book)
                added += 1

        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            return jsonify({"error": "Unable to save books"}), 409

        return jsonify({
            "message": "Books saved successfully",
            "added": added
        }), 201

#Update reading progress (PATCH)
@app.route("/api/my-books/<int:reading_id>", methods=["PATCH"])
def update_reading_progress(reading_id):

    data = request.get_json(silent=True) or {}
    progress = data.get("Reading_Progress")

    if type(progress) is not int or not 0 <= progress <= 100:
        return jsonify({"error": "Invalid progress"}), 400

    with Session(engine) as db:

        customer = get_current_customer(db)

        if customer is None:
            return jsonify({"error": "Unauthorized"}), 401

        item = db.query(ReadingList).filter_by(
            Reading_ID=reading_id,
            Customer_ID=customer.Customer_ID
        ).first()

        if item is None:
            return jsonify({"error": "Book not found"}), 404

        item.Reading_Progress = progress

        db.commit()

        return jsonify({
            "message": "Progress updated",
            "Reading_Progress": item.Reading_Progress,
            "Reading_Status": item.Reading_Status
        })

#Deleting books (DELETE)
@app.route("/api/my-books/<int:reading_id>", methods=["DELETE"])
def delete_my_book(reading_id):
    
    with Session(engine) as db:

        customer = get_current_customer(db)

        if customer is None:
            return jsonify({
                "error":"Unauthorized"
            }), 401

        item = db.query(ReadingList).filter_by(
            Reading_ID = reading_id,
            Customer_ID = customer.Customer_ID
        ).first()

        if item is None:
            return jsonify({
                "error": "Book not found"
            }), 404

        db.delete(item)

        db.commit()

        return jsonify({
            "message":"Book removed successfully"
        }), 200

#============================================================
# NEW ARRIVALS MANAGEMENT.
#===========================================================

#New Arrivals page
@app.route("/new-arrivals")
def new_arrivals_page():

    if session.get("user_id") is None:
        return redirect("/")

    return send_from_directory(
        "New_Arrivals",
        "New_Arrivals.html"
    )

#New Arrivals files
@app.route("/New_Arrivals/<path:filename>")
def new_arrivals_files(filename):

    return send_from_directory(
        "New_Arrivals",
        filename
    )

#Get new arrivals.
@app.route("/api/books/new-arrivals", methods=["GET"])
def get_new_arrivals():

    today = date.today()

    cutoff_date = today - timedelta(days=30)

    with Session(engine) as db:

        books = db.scalars(

            select(Book)

            .where(Book.Date_Added > cutoff_date)

            .where(Book.Date_Added <= today)

            .order_by(Book.Date_Added.desc(),
                      Book.Book_ID.desc())

        ).all()

        return jsonify([

            {
                "Book_ID": book.Book_ID,
                "Title": book.Title,
                "Author": book.Author,
                "Genre": book.Genre,
                "Published_Year": book.Published_Year,
                "Price": float(book.Price),
                "Stock": book.Stock,
                "Date_Added": book.Date_Added.isoformat()
            }

            for book in books
        ])

#============================================================
# AI QUERY ASSISTANT MANAGEMENT.
#===========================================================

#Ai Assistant static files
@app.route("/AI_Assistant/<path:filename>")
def ai_assistant_files(filename):

    return send_from_directory(
        "AI_Assistant",
        filename
    )

#AI Query 
@app.route("/api/ai-query", methods=["POST"])
def ai_query():

    user_id = session.get("user_id")

    if user_id is None:
        return jsonify({
            "error": "User not authenticated"
        }), 401

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid data"
        }), 400

    question = data.get("question")

    if not isinstance(question, str):
        return jsonify({
            "error": "The question must be text"
        }), 400

    question = question.strip()

    if not question or len(question) > 500:
        return jsonify({
            "error": "The question must be between 1 and 500 characters"
        }), 400

    #Connect the database and process the question
    try:

        with Session(engine) as db:
            account = db.get(user_account, user_id)

            if account is None:
                return jsonify({
                    "error": "Account not found"
                }), 401

            result = process_question(question, db, account)

            return jsonify({
                "answer": result
            }), 200

    except (ResponseError, RequestError, ConnectionError):

        return jsonify({
            "answer": "The AI assistant is currently unavailable.",
            "results": []
        }), 503

    except SQLAlchemyError:

        app.logger.exception("AI database query failed")

        return jsonify({
            "answer": "Unable to retrieve library information.",
            "results": []
        }), 500

#============================================================
# APPLICATION ENTRY POINT.
#===========================================================
  
if __name__ == "__main__":
    app.run(debug=True)
    
