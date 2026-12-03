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
        "recommend_books",
        "library_insights",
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
- recommend_books
- library_insights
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
- For personalized book recommendations, use recommend_books.
- For recommend_books, use sort_by as null.
- For recommend_books, use a default limit of 5 unless
  the user specifies another number.
- For questions about what to read next, use recommend_books.
- For questions about reading habits, favourite genres,
  library summaries or reading insights, use library_insights.
- For library_insights, use sort_by as null.
- For library_insights, use search_value as null.
- The system determines whether to return personal or
  library-wide insights based on the authenticated account.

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

Question: Recommend five books based on my reading history.
Response:
{
    "operation": "recommend_books",
    "sort_by": null,
    "direction": "desc",
    "limit": 5,
    "search_value": null
}

Question: Summarize my reading habits.
Response:
{
    "operation": "library_insights",
    "sort_by": null,
    "direction": "desc",
    "limit": 10,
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

# Personalized book recommendation engine.
def recommend_books(db, account, limit=5):

    # Verify that the account belongs to a customer.
    if (
        account is None
        or account.Is_Admin
        or account.Customer_ID is None
    ):
        return {
            "answer": "A customer account is required.",
            "results": []
        }

    customer_id = account.Customer_ID

    # Retrieve books already in the customer's reading list.
    existing_books = (
        select(ReadingList.Book_ID)
        .where(
            ReadingList.Customer_ID == customer_id
        )
    )

    # Identify the customer's preferred genres.
    genre_count = func.count(Book.Book_ID)

    genre_statement = (
        select(
            Book.Genre,
            genre_count.label("Total_Books")
        )
        .join(
            ReadingList,
            Book.Book_ID == ReadingList.Book_ID
        )
        .where(
            ReadingList.Customer_ID == customer_id,
            Book.Genre.is_not(None),
            Book.Genre != ""
        )
        .group_by(Book.Genre)
        .order_by(
            genre_count.desc(),
            Book.Genre.asc()
        )
        .limit(3)
    )

    preferred_genres = db.execute(
        genre_statement
    ).all()

    # Extract the genre names.
    genres = [
        row.Genre for row in preferred_genres
    ]

    # Find available books not already in the reading list.
    statement = (
        select(Book)
        .where(
            Book.Book_ID.not_in(existing_books),
            Book.Stock > 0
        )
    )

    # Recommend books based on preferred genres.
    if genres:

        statement = (
            statement
            .where(Book.Genre.in_(genres))
            .order_by(Book.Title.asc())
            .limit(limit)
        )

        books = db.scalars(statement).all()

        if books:
            return {
                "answer": (
                    "Based on your reading history, "
                    "your preferred genres are "
                    + ", ".join(genres)
                    + f". Here are {len(books)} "
                    "recommended books for you."
                ),
                "results": [
                    serialize_book(book)
                    for book in books
                ]
            }

    # Fallback: recommend popular books if there is
    # no reading history or no matching books.
    total_sold = func.coalesce(
        func.sum(Order.Quantity), 0
    )

    popular_statement = (
        select(Book)
        .outerjoin(
            Order,
            Book.Book_ID == Order.Book_ID
        )
        .where(
            Book.Book_ID.not_in(existing_books),
            Book.Stock > 0
        )
        .group_by(Book.Book_ID)
        .order_by(
            total_sold.desc(),
            Book.Title.asc()
        )
        .limit(limit)
    )

    books = db.scalars(popular_statement).all()

    return {
        "answer": (
            f"Here are {len(books)} popular books "
            "you might enjoy."
        ),
        "results": [
            serialize_book(book)
            for book in books
        ]
    }

# Generate personalized or library-wide insights.
def library_insights(db, account):

    if account is None:
        return {
            "answer": "Authentication is required.",
            "results": []
        }

    # Administrator insights.
    if account.Is_Admin:

        total_books = db.scalar(
            select(func.count(Book.Book_ID))
        ) or 0

        total_customers = db.scalar(
            select(func.count(Customer.Customer_ID))
        ) or 0

        total_orders = db.scalar(
            select(func.count(Order.Order_ID))
        ) or 0

        total_revenue = db.scalar(
            select(func.sum(Order.Total_Amount))
        ) or 0

        # Find the most selected genre in reading lists.
        genre_count = func.count(ReadingList.Book_ID)

        genre_statement = (
            select(
                Book.Genre,
                genre_count.label("Total")
            )
            .join(
                ReadingList,
                Book.Book_ID == ReadingList.Book_ID
            )
            .where(
                Book.Genre.is_not(None),
                Book.Genre != ""
            )
            .group_by(Book.Genre)
            .order_by(
                genre_count.desc(),
                Book.Genre.asc()
            )
            .limit(1)
        )

        top_genre = db.execute(
            genre_statement
        ).first()

        favourite_genre = (
            top_genre.Genre
            if top_genre
            else "No reading data"
        )

        return {
            "answer": (
                f"The library contains {total_books} "
                f"book titles and {total_customers} customers. "
                f"A total of {total_orders} orders have "
                f"been recorded. The most selected genre "
                f"in reading lists is {favourite_genre}."
            ),
            "results": [
                {
                    "Metric": "Total Book Titles",
                    "Value": total_books
                },
                {
                    "Metric": "Total Customers",
                    "Value": total_customers
                },
                {
                    "Metric": "Total Orders",
                    "Value": total_orders
                },
                {
                    "Metric": "Recorded Revenue",
                    "Value": f"€{float(total_revenue):.2f}"
                },
                {
                    "Metric": "Most Selected Genre",
                    "Value": favourite_genre
                }
            ]
        }

    # Personal insights for normal users.
    if account.Customer_ID is None:
        return {
            "answer": "A customer account is required.",
            "results": []
        }

    customer_id = account.Customer_ID

    statement = (
        select(
            Book.Genre,
            ReadingList.Reading_Progress
        )
        .join(
            ReadingList,
            Book.Book_ID == ReadingList.Book_ID
        )
        .where(
            ReadingList.Customer_ID == customer_id
        )
    )

    rows = db.execute(statement).all()

    if not rows:
        return {
            "answer": (
                "Your reading list is empty. "
                "Add some books to receive "
                "personalized reading insights."
            ),
            "results": []
        }

    total_books = len(rows)

    progress = [
        row.Reading_Progress or 0
        for row in rows
    ]

    finished = sum(
        p == 100 for p in progress
    )

    reading = sum(
        0 < p < 100 for p in progress
    )

    not_started = sum(
        p == 0 for p in progress
    )

    average_progress = round(
        sum(progress) / total_books, 2
    )

    completion_rate = round(
        finished / total_books * 100, 2
    )

    # Calculate genre preferences.
    genre_counts = {}

    for row in rows:

        genre = row.Genre

        if genre and genre.strip():

            genre = genre.strip()

            genre_counts[genre] = (
                genre_counts.get(genre, 0) + 1
            )

    favourite_genre = (
        max(genre_counts, key=genre_counts.get)
        if genre_counts
        else "Unknown"
    )

    return {
        "answer": (
            f"You have {total_books} books in your "
            f"personal library. Your most selected genre "
            f"is {favourite_genre}. "
            f"You have completed {completion_rate}% "
            f"of your books, and your average reading "
            f"progress is {average_progress}%."
        ),
        "results": [
            {
                "Metric": "Total Books",
                "Value": total_books
            },
            {
                "Metric": "Finished",
                "Value": finished
            },
            {
                "Metric": "Currently Reading",
                "Value": reading
            },
            {
                "Metric": "Not Started",
                "Value": not_started
            },
            {
                "Metric": "Average Reading Progress",
                "Value": f"{average_progress}%"
            },
            {
                "Metric": "Completion Rate",
                "Value": f"{completion_rate}%"
            },
            {
                "Metric": "Most Selected Genre",
                "Value": favourite_genre
            }
        ]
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

    # Personalized book recommendations.
    elif operation == "recommend_books":

        return recommend_books(
            db,
            account,
            limit
        )

    # AI library insights.
    elif operation == "library_insights":

        return library_insights(
            db,
            account
        )
    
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