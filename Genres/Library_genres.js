// ============================================================
// 1. GLOBAL VARIABLES
// ============================================================

let allBooks = [];

const colors = [
    "#e7bbeb",
    "#f4b6c2",
    "#b9d5ee",
    "#c4e1c1",
    "#f5d5a7",
    "#d5c2ef",
    "#b5e0dc",
    "#edc4d6"
];


// ============================================================
// 2. LOAD BOOKS FROM DATABASE
// ============================================================

async function loadBooks() {

    try {

        const response = await fetch("/api/books");

        if (!response.ok) {
            throw new Error("Unable to load books");
        }

        allBooks = await response.json();

        createGenreBubbles();

    } catch (error) {

        console.error(error);

        document.getElementById("errorMessage").textContent =
            "Unable to load genres.";

    }
}


// ============================================================
// 3. CREATE GENRE BUBBLES
// ============================================================

function createGenreBubbles() {

    const container =
        document.getElementById("genreContainer");

    container.innerHTML = "";

    const genres = [...new Set(
        allBooks
            .map(book => book.Genre?.trim())
            .filter(Boolean)
    )].sort();

    genres.forEach((genre, index) => {

        const bubble = document.createElement("button");

        bubble.type = "button";

        bubble.className = "genre-bubble";

        bubble.textContent = genre;

        bubble.style.backgroundColor =
            colors[index % colors.length];

        bubble.addEventListener("click", () => {

            document.querySelectorAll(".genre-bubble")
                .forEach(button => {
                    button.classList.remove("active");
                });

            bubble.classList.add("active");

            showGenreBooks(genre);

        });

        container.appendChild(bubble);

    });
}


// ============================================================
// 4. FILTER BOOKS BY SELECTED GENRE
// ============================================================

function showGenreBooks(selectedGenre) {

    const filteredBooks = allBooks.filter(book =>
        book.Genre?.trim().toLowerCase() ===
        selectedGenre.toLowerCase()
    );

    document.getElementById("booksSection").hidden = false;

    document.getElementById("tableTitle").textContent =
        selectedGenre + " Books";

    document.getElementById("bookCount").textContent =
        "Total books: " + filteredBooks.length;

    displayBooks(filteredBooks);
}


// ============================================================
// 5. DISPLAY BOOKS IN TABLE
// ============================================================

function displayBooks(books) {

    const tableBody =
        document.getElementById("booksTable");

    tableBody.innerHTML = "";

    books.forEach(book => {

        const row = document.createElement("tr");

        const values = [
            book.Book_ID,
            book.Title,
            book.Author,
            book.Genre,
            book.Published_Year,
            book.Price != null
                ? "€" + Number(book.Price).toFixed(2)
                : "-"
        ];

        values.forEach(value => {

            const cell = document.createElement("td");

            cell.textContent = value ?? "-";

            row.appendChild(cell);

        });

        tableBody.appendChild(row);

    });
}


// ============================================================
// 6. INITIALIZE PAGE
// ============================================================

document.addEventListener("DOMContentLoaded", loadBooks);