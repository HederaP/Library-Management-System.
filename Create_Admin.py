from sqlalchemy.orm import Session
from sqlalchemy import select
from werkzeug.security import generate_password_hash
from getpass import getpass

from database_setup import engine, user_account

username = input("Enter the Username: ").strip()
email = input("Enter the email: ").strip().lower()
password = getpass("Enter the password: ")

with Session(engine) as session:

    existing_admin = session.scalar(
        select(user_account).where(
            (user_account.Username == username) |
            (user_account.Email == email)
        )
    )

    #needs to fill all the fields
    if not username or not email or not password:
        print("All fields are required")

    #If the existing account is not unknown
    elif existing_admin is not None:
        print("This account already exists!")

    else:
        #create admin account

        Admin = user_account(
            Customer_ID = None,
            Username = username,
            Email = email,
            Password_Hash = generate_password_hash(password),
            Is_Admin = True
        )
    
        session.add(Admin)
        session.commit()

        print("Admin Account successfully created!")
    
