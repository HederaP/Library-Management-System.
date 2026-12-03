# Library Management System

A full-stack web app for running a small library: books, customers, orders, and also adding the reader's own progress. It has two sides, one for admin and the other for the user, plus an AI assistant which answers questions based on the data

### For administrators
Add, view, edit, delete books, customers and orders
Search records by specific fields.
Keep an eye on book invetory and what customers have bought.
Also AI assistant makes it possible to view stats without needing to dig through the database.

**Note**: To see the Admin Page:
Username: HederaP
Password: 987654321

### For users
Sign up and log in
Browse the collection and search by title, author or genre.
Filter by genre ot checks whats trending and also the new arrivals.
Build the personal reading list and mark each book as "Not Started", "Reading" or "Finished"

**Example**: 
Email: MariaMe@gmail.com
Password: 123456789

#### New Arrivals
When an admin adds a book, it gets an arrival date and shows the New Arrivals for 30 days. After that time it stays in the catalogue like any other book, just without the "New Label"

#### The AI query agent
The assistant runs on a local model: Qwen2.5 3B, served through Ollama. Nothing leave the machine. Can be asked questions like:

"Who owns the most books?"
"Which is the most popular book?"
"Show me the five most expensive books."
"Show me books from the romance genre."
"Show me my reading list."
"How many books have I finished?"

#### How a question gets answered

1. Type a question
2. The frontend sends it to the Flask.
3. The local LLM turn it into a structured query.
4. Pydantic validates the generated query.
5. Account permissions are evaluated.
6. SQLAlchemy executes the corresponding predefined database operation.
6. Result are returned through the API
7. JavaScript displays the results as formatted tables or summaries

The AI model does not directly execute arbitrary SQL statements. Instead, it generates structured instructions that are translated into predefined database operations.

The assistant is designed to perform read-only operations and restrict access to administrative information according to the authenticated account's permissions.

#### Technologies Used

*Python*: Backend development and application logic
*Flask*: Web framework and REST API development
*SQLAlchemy*: Object-relational mapping and database management
*SQLite*: Relational database storage
*Pandas*: Dataset processing and data manipulation
*HTML5*: Frontend structured
*CSS3*: Interface design and styling
*JavaScript*: Dynamic frontend functionality and API communication
*Ollama*: Local LLM hosting
*Qwen2.5 3B*: Natural language interpretation
*Pydantic*: Structured AI query validation
*Git and GitHub*: Respository management

### Database Architecture

Realtional SQlite database managed through SQLAlchemy

The entities are:
Book: Book information, genres, prices and inventory
Customer: Customer information
Order: Book purchased and transaction information
User Account: Authentification and account permission
ReadingList: User-specific books and reading progress

The database architecture establishes relationships between customers, books, orders and user accounts, allowing efficient information retrieval and personalized functionality.

### Insallation and Setup

##### Requirements
Before running the application, make sure the following are installed:
1. Python (Python 3.13 was used during development)
2. Ollama
3. A web browser
4. Git (optional)

##### Download the project
Clone the GitHub repository or download it as a ZIP file. 

##### Install the python libraries
In the terminal write:
    **python -m pip install flask sqlalchemy pandas ollama pydantic httpx**

##### Set up the AI model
The application uses Qwen2.5 3B through Ollama.

Download the model:
    **ollama pull qwen2.5:3b**

Make sure Ollama is running. If it is not already running, start it in a separate terminal:
    **ollama serve**

**Note**: Model runs locally, so no paid API subscription or external API key is required

##### Set up the database
For a fresh installation, create the database tables:
    **python database_setup.py**

Import the datasets:
    **python importing.py**

If using an older version of the database, run the database update script when necessary:
    **python Update_Database.py**

##### Create an administrator account
To access the administrator dashboard, create an administrator account by running:
    **python Create_Admin.py**

Enter the requested credentials in the terminal.
Regular users can create an account directly through the registration page.

##### Generate the secret key
The Flask application uses a secret key for session management.
For Windows PowerShell:
    **$env:SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")** 

The secret key should not be shared or uploaded to GitHub.

##### Run the application
In the same terminal, run:
    **python App.py**

Open the following address in your browser:
    http://127.0.0.1:5000/login

Both Flask and Ollama must be running to use the AI assistant.

### Security and Access Control
The application uses several mechanisms to manage access to the database and protect user information:

1. Password hashing.
2. Session-based authentication.
3. Separate permissions for administrators and regular users.
4. Restricted administrative database operations.
5. User-specific reading lists and reading progress.
6. Validation of AI-generated queries.
7.Read-only database access through the AI assistant.
8. The application is designed for local development and demonstration.

## Automated Testing

The application includes 24 automated unit and
integration tests implemented using pytest.

Tests cover authentication, authorization, book
management, reading list management and AI query
validation.

Integration tests use isolated temporary SQLite
databases to protect existing application data.

Run the tests:

    python -m pytest tests -v

Results: 24/24 tests passed.

 ### Future Improvements

The project could be further developed by integrating AI-powered book recommendations based on users' reading history and genre preferences, alongside a Library Insights dashboard providing reading and purchasing statistics. Other potential improvements include automated unit and integration testing, more advanced inventory and sales analytics, Docker and Docker Compose integration, deployment to a hosting provider, and improved mobile responsiveness to make the application more accessible across different devices.

