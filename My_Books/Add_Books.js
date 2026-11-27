let allBooks = [];

const selectedBooks = new Set();

async function loadBooks() {
    try {
        const response = await fetch("/api/books");

        if (!response.ok) {
            throw new Error("Unable to load Books");
        }

        allBooks = await response.json();

        allBooks.sort(
            (a, b) => a.Title.localCompare(b.Title)
        );
        displayBooks(allBooks);
    
    } catch (error) {
        console.error(error);
        alert("Unable to load books.");
    }
}

function displayBooks(Books) {
    const booklist = document.getElementById("booklist");

    booklist.innerHTML= "";

    Books.forEach(book => {

        const card = document.createElement("div");
        card.className = "book";

        const title= document.createElement("h3");
        title.textContent = book.Title;

        const author= document.createElement("p");
        author.textContent = "Author: " + book.Author;

        const genre = document.createElement("p");
        genre.textContent = "Genre: " + book.Genre;

        const checkbox = document.createElement("input");
        checkbox.type = "checkbox";

        checkbox.checked = selectedBooks.has(book.Book_ID);

        checkbox.addEventListener("change", function () {

            selectBook(book.Book_ID, checkbox.checked);

        });

        const label = document.createElement("label");
        label.append(checkbox, " Select Book");

        card.append(title, author, genre, label);

        bookList.appendChild(card);

    });
}


function selectBook(bookId, checked) {

    if (checked) {
        selectedBooks.add(bookId);
    } else {
        selectedBooks.delete(bookId);
    }

    document.getElementById("selectedCount").textContent =
        selectedBooks.size + " books selected";
}


document.getElementById("searchBar")
    .addEventListener("input", function () {

        const search = this.value.toLowerCase();

        const filteredBooks = allBooks.filter(book =>

            book.Title.toLowerCase().includes(search) ||

            book.Author.toLowerCase().includes(search)

        );

        displayBooks(filteredBooks);

    });


document.getElementById("saveBooksBtn")
    .addEventListener("click", async function () {

        if (selectedBooks.size === 0) {
            alert("Please select at least one book.");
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

                alert("Unable to save books.");

            }

        } catch (error) {

            console.error(error);

            alert("Something went wrong.");

        } finally {

            this.disabled = false;

        }
    });

loadBooks();        