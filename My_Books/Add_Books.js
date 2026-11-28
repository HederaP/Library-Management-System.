
let allBooks = [];

const selectedBooks = new Set();

// 1. Load all books from the database

async function loadBooks() {
    try {
        const response = await fetch("/api/books");

        if (!response.ok) {
            throw new Error("Unable to load books");
        }

        allBooks = await response.json();

        allBooks.sort(
            (a, b) => a.Title.localeCompare(b.Title)
        );

        displayBooks(allBooks);

    } catch (error) {
        console.error(error);

        document.getElementById("bookList").textContent =
            "Unable to load books.";
    }
}


// 2. Display all available books

function displayBooks(books) {

    const bookList = document.getElementById("bookList");

    bookList.innerHTML = "";

    books.forEach(book => {

        const card = document.createElement("div");
        card.className = "book";

        const info = document.createElement("div");
        info.className = "book-info";

        const title = document.createElement("h3");
        title.textContent = book.Title;

        const author = document.createElement("p");
        author.textContent = "Author: " + book.Author;

        const details = document.createElement("div");
        details.className = "book-details";

        const genre = document.createElement("span");
        genre.textContent = "Genre: " + book.Genre;

        const year = document.createElement("span");
        year.textContent = "Published: " + book.Published_Year;

        const stock = document.createElement("span");
        stock.textContent = "Stock: " + book.Stock;

        stock.className = book.Stock > 0
            ? "available"
            : "unavailable";

        const price = document.createElement("span");
        price.className = "price";

        price.textContent =
            "Price: €" + Number(book.Price).toFixed(2);

        details.append(genre, year, stock, price);

        info.append(title, author, details);

        const addButton = document.createElement("button");

        addButton.className = "add-btn";
        addButton.textContent = "+ Add";

        if (selectedBooks.has(book.Book_ID)) {

            card.classList.add("selected");
            addButton.classList.add("selected");
            addButton.textContent = "✓ Added";
        }

        addButton.addEventListener("click", function () {

            toggleBook(book.Book_ID);

            const isSelected =
                selectedBooks.has(book.Book_ID);

            card.classList.toggle("selected", isSelected);

            addButton.classList.toggle(
                "selected", isSelected
            );

            addButton.textContent = isSelected
                ? "✓ Added"
                : "+ Add";

        });

        card.append(info, addButton);

        bookList.appendChild(card);

    });
}


// 3. Select and deselect books

function toggleBook(bookId) {

    if (selectedBooks.has(bookId)) {
        selectedBooks.delete(bookId);
    } else {
        selectedBooks.add(bookId);
    }

    updateSelectedCount();
}


// 4. Update the selected books counter

function updateSelectedCount() {

    const count = selectedBooks.size;

    document.getElementById("selectedCount").textContent =
        count + " books selected";

    const getButton = document.getElementById("getBooksBtn");

    getButton.textContent =
        "Get Selected Books (" + count + ")";

    getButton.disabled = count === 0;
}


// 5. Search books

document.getElementById("searchBar")
    .addEventListener("input", function () {

        const search = this.value.toLowerCase();

        const filteredBooks = allBooks.filter(book =>

            String(book.Title).toLowerCase().includes(search) ||

            String(book.Author).toLowerCase().includes(search) ||

            String(book.Genre).toLowerCase().includes(search)

        );

        displayBooks(filteredBooks);

    });


// 6. Save selected books to the user's reading list

document.getElementById("getBooksBtn")
    .addEventListener("click", async function () {

        if (selectedBooks.size === 0) {
            return;
        }

        this.disabled = true;

        try {

            const response = await fetch("/api/my-books", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    Book_IDs: Array.from(selectedBooks)
                })

            });

            if (response.ok) {

                window.location.href = "/my-books";

            } else {

                const data = await response.json()
                    .catch(() => ({}));

                alert(
                    data.error ||
                    "Unable to save selected books."
                );

            }

        } catch (error) {

            console.error(error);

            alert("Unable to connect to the server.");

        } finally {

            this.disabled = selectedBooks.size === 0;

        }

    });


// 7. Load the catalogue

loadBooks();

