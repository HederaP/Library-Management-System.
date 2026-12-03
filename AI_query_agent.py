#Import necessary libraries and modules
import ollama
import json

from pydantic import BaseModel, Field, ValidationError
from typing import Literal, Optional

from sqlalchemy import select, func, or_
from sqlalchemy.orm import Session

from database_setup import (
    engine,
    Book,
    Customer,
    Order,
    ReadingList
)

#Defining the AI model and available database columns.
MODEL = "qwen2.5:3b"

BOOK_COLUMNS = {
    "Book_ID": Book.Book_ID,
    "Title": Book.Title,
    "Author": Book.Author,
    "Genre": Book.Genre,
    "Published_Year": Book.Published_Year,
    "Price": Book.Price,
    "Stock": Book.Stock
}

#Adding a Pydantic model to validate the AI-generated query structure.
class LibraryQuery(BaseModel):

    operation: Literal[
        "list_books",
        "search_books",
        "popular_books",
        "books_by_genre",
        "top_customers",
        "my_books",
        "reading_progress",
        "unsupported"
    ]

    sort_by: Optional[Literal[
        "Book_ID",
        "Title",
        "Author",
        "Genre",
        "Published_Year",
        "Price",
        "Stock"
    ]] = None

    direction: Literal["asc", "desc"] = "desc"

    limit: Optional[int] = Field(
        default=10,
        ge=1,
        le=100
    )

    search_value: Optional[str] = Field(
        default=None,
        max_length=200
    )

#System prompt: Gives instructions and examples to the AI.
SYSTEM_PROMPT = """
You are an AI assistant for a Library Management System.

Your task is to translate natural language questions
into structured JSON queries.

Available operations:
- list_books
- search_books
- popular_books
- books_by_genre
- top_customers
- my_books
- reading_progress
- unsupported

Available book columns:
- Book_ID
- Title
- Author
- Genre
- Published_Year
- Price
- Stock

Return only a JSON object with these fields:

{
    "operation": "list_books",
    "sort_by": "Price",
    "direction": "desc",
    "limit": 5,
    "search_value": null
}

Use null for fields that are not relevant.
Use "unsupported" if the question cannot be answered
using the available operations.

Do not generate SQL.
Do not invent database results.
Rules:
- For top_customers, use sort_by as null.
- For popular_books, use sort_by as null.
- For questions asking who or which is the most,
  return limit as 1.
- If the user specifies a number of results,
  use that number as the limit.
- If no number is specified, use a default limit of 10.
- Never invent column names.

Examples:

Question: Who owns the most books?
Response:
{
    "operation": "top_customers",
    "sort_by": null,
    "direction": "desc",
    "limit": 1,
    "search_value": null
}

Question: Show the five most expensive books.
Response:
{
    "operation": "list_books",
    "sort_by": "Price",
    "direction": "desc",
    "limit": 5,
    "search_value": null
}

Question: Which is the most popular book?
Response:
{
    "operation": "popular_books",
    "sort_by": null,
    "direction": "desc",
    "limit": 1,
    "search_value": null
}
"""

#Query translation function where converts natural language into structured instructions.
def translate_question(question):

    response = ollama.chat(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": question
            }
        ],
        format=LibraryQuery.model_json_schema(),
        options={"temperature": 0}
    )

    content = response["message"]["content"]

    validated_query = LibraryQuery.model_validate_json(content)

    return validated_query.model_dump()

#Create a book serialization function to convert SQLAlchemy Book objects into dictionaries
def serialize_book(book):

    return {
        "Book_ID": book.Book_ID,
        "Title": book.Title,
        "Author": book.Author,
        "Genre": book.Genre,
        "Published_Year": book.Published_Year,
        "Price": float(book.Price),
        "Stock": book.Stock
    }

#Execute the database queries
def execute_query(query, db, account=None):

    operation = query["operation"]
    limit = query.get("limit") or 10
    search_value = query.get("search_value")
    direction = query.get("direction", "desc")

    # List books
    if operation == "list_books":

        column = BOOK_COLUMNS.get(
            query.get("sort_by") or "Title"
        )

        if direction == "desc":
            sorting = column.desc()
        else:
            sorting = column.asc()

        statement = (
            select(Book)
            .order_by(sorting)
            .limit(limit)
        )

        books = db.scalars(statement).all()

        return {
            "answer": f"Found {len(books)} books.",
            "results": [
                serialize_book(book) for book in books
            ]
        }

    #Search books.
    elif operation == "search_books":

        if not search_value or not search_value.strip():
            return {
                "answer": "Please specify a title or author.",
                "results": []
            }

        statement = (
            select(Book)
            .where(
                or_(
                    Book.Title.contains(
                        search_value, autoescape=True
                    ),
                    Book.Author.contains(
                        search_value, autoescape=True
                    )
                )
            )
            .order_by(Book.Title.asc())
            .limit(limit)
        )

        books = db.scalars(statement).all()

        return {
            "answer": f"Found {len(books)} matching books.",
            "results": [
                serialize_book(book) for book in books
            ]
        }

    #Get books by genre
    elif operation == "books_by_genre":

        if not search_value or not search_value.strip():
            return {
                "answer": "Please specify a genre.",
                "results": []
            }

        statement = (
            select(Book)
            .where(
                func.lower(Book.Genre) ==
                search_value.strip().lower()
            )
            .order_by(Book.Title.asc())
            .limit(limit)
        )

        books = db.scalars(statement).all()

        return {
            "answer": f"Books in the {search_value} genre.",
            "results": [
                serialize_book(book) for book in books
            ]
        }

    #Get popular books
    elif operation == "popular_books":

        total_sold = func.sum(Order.Quantity)

        statement = (
            select(
                Book.Book_ID,
                Book.Title,
                Book.Author,
                total_sold.label("Total_Sold")
            )
            .join(
                Order,
                Book.Book_ID == Order.Book_ID
            )
            .group_by(
                Book.Book_ID,
                Book.Title,
                Book.Author
            )
            .order_by(total_sold.desc())
            .limit(limit)
        )

        rows = db.execute(statement).mappings().all()

        return {
            "answer": "Most popular books by sales.",
            "results": [dict(row) for row in rows]
        }

    #Customers ranked by books purchased
    elif operation == "top_customers":

        if account is None or not account.Is_Admin:

            return {
                "answer": "This information is restricted to administrators.",
                "results": []
            }

        total_books = func.sum(Order.Quantity)

        statement = (
            select(
                Customer.Customer_ID,
                Customer.Name,
                total_books.label("Total_Books")
            )
            .join(
                Order,
                Customer.Customer_ID == Order.Customer_ID
            )
            .group_by(
                Customer.Customer_ID,
                Customer.Name
            )
            .order_by(total_books.desc())
            .limit(limit)
        )

        rows = db.execute(statement).mappings().all()

        return {
            "answer": "Customers ranked by books purchased.",
            "results": [dict(row) for row in rows]
        }

    #Personal reading list.
    elif operation == "my_books":

        if (
            account is None
            or account.Is_Admin
            or account.Customer_ID is None
        ):
            return {
                "answer": "A customer account is required.",
                "results": []
            }

        statement = (
            select(
                Book.Title,
                Book.Author,
                Book.Genre,
                ReadingList.Reading_Progress
            )
            .join(
                ReadingList,
                Book.Book_ID == ReadingList.Book_ID
            )
            .where(
                ReadingList.Customer_ID ==
                account.Customer_ID
            )
            .order_by(Book.Title.asc())
            .limit(limit)
        )

        rows = db.execute(statement).mappings().all()

        return {
            "answer": "Here is your reading list.",
            "results": [dict(row) for row in rows]
        }

    #Reading progress statistics.
    elif operation == "reading_progress":

        if (
            account is None
            or account.Is_Admin
            or account.Customer_ID is None
        ):
            return {
                "answer": "A customer account is required.",
                "results": []
            }

        statement = (
            select(ReadingList.Reading_Progress)
            .where(
                ReadingList.Customer_ID ==
                account.Customer_ID
            )
        )

        progress = db.scalars(statement).all()

        finished = sum(p == 100 for p in progress)

        reading = sum(
            0 < p < 100 for p in progress
        )

        not_started = sum(p == 0 for p in progress)

        return {
            "answer": "Here are your reading statistics.",
            "results": [
                {
                    "Total_Books": len(progress),
                    "Finished": finished,
                    "Reading": reading,
                    "Not_Started": not_started
                }
            ]
        }
    
    else:

        return {
            "answer": "I cannot answer that library question.",
            "results": []
        }

#Connect translation, validation and execution.

def process_question(question, db, account=None):

    try:

        query = translate_question(question)

        result = execute_query(
            query,
            db,
            account
        )

        return result

    except ValidationError:

        return {
            "answer": "Unable to generate a valid query.",
            "results": []
        }

#Test from terminal.    
if __name__ == "__main__":

    question = input("Ask the library assistant: ")

    with Session(engine) as db:

        result = process_question(question, db)

        print(json.dumps(result, indent=4))