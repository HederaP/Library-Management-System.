# Helper function for normal user authentication.
def login_user(client):

    return client.post(
        "/api/login",
        json={
            "username": "testuser",
            "password": "TestPassword123"
        }
    )


# Helper function for administrator authentication.
def login_admin(client):

    return client.post(
        "/api/login",
        json={
            "username": "testadmin",
            "password": "AdminPassword123"
        }
    )


# Test successful user login.
def test_user_login(client):

    response = login_user(client)

    assert response.status_code == 200
    assert response.get_json()["is_admin"] is False


# Test successful administrator login.
def test_admin_login(client):

    response = login_admin(client)

    assert response.status_code == 200
    assert response.get_json()["is_admin"] is True


# Test incorrect password.
def test_invalid_password(client):

    response = client.post(
        "/api/login",
        json={
            "username": "testuser",
            "password": "WrongPassword"
        }
    )

    assert response.status_code == 401


# Test registration.
def test_registration(client):

    response = client.post(
        "/api/register",
        json={
            "name": "New Customer",
            "email": "new@example.com",
            "password": "NewPassword123",
            "phone": "000000001",
            "city": "Tirana",
            "country": "Albania"
        }
    )

    assert response.status_code == 201

    login_response = client.post(
        "/api/login",
        json={
            "username": "new@example.com",
            "password": "NewPassword123"
        }
    )

    assert login_response.status_code == 200


# Test logout.
def test_logout(client):

    assert login_user(client).status_code == 200

    response = client.post("/api/logout")

    assert response.status_code == 200

    response = client.get("/api/my-books")

    assert response.status_code == 401

# Test retrieving books.
def test_get_books(client):

    response = client.get("/api/books")

    assert response.status_code == 200

    books = response.get_json()

    assert len(books) == 1
    assert books[0]["Title"] == "Test Book"


# Test administrator book creation.
def test_create_book(client):

    assert login_admin(client).status_code == 200

    response = client.post(
        "/api/books",
        json={
            "Title": "New Book",
            "Author": "New Author",
            "Genre": "Mystery",
            "Published_Year": 2025,
            "Price": 20.00,
            "Stock": 5
        }
    )

    assert response.status_code == 201

    books = client.get("/api/books").get_json()

    assert any(
        book["Title"] == "New Book"
        for book in books
    )


# Test administrator book editing.
def test_update_book(client):

    assert login_admin(client).status_code == 200

    response = client.patch(
        "/api/books/1",
        json={
            "Price": 25.00
        }
    )

    assert response.status_code == 200

    books = client.get("/api/books").get_json()

    assert books[0]["Price"] == 25.00


# Test administrator book deletion.
def test_delete_book(client):

    assert login_admin(client).status_code == 200

    response = client.delete("/api/books/1")

    assert response.status_code == 200

    books = client.get("/api/books").get_json()

    assert books == []

# Test guest access to customer information.
def test_guest_admin_access(client):

    response = client.get("/api/customers")

    assert response.status_code == 403


# Test normal user access to administrator data.
def test_user_admin_access(client):

    assert login_user(client).status_code == 200

    response = client.get("/api/customers")

    assert response.status_code == 403


# Test administrator access to customer information.
def test_admin_customer_access(client):

    assert login_admin(client).status_code == 200

    response = client.get("/api/customers")

    assert response.status_code == 200


# Test unauthorized book creation.
def test_unauthorized_book_creation(client):

    assert login_user(client).status_code == 200

    response = client.post(
        "/api/books",
        json={
            "Title": "Unauthorized Book"
        }
    )

    assert response.status_code == 403


# Test unauthorized AI access.
def test_unauthorized_ai_access(client):

    response = client.post(
        "/api/ai-query",
        json={
            "question": "Show all books"
        }
    )

    assert response.status_code == 401