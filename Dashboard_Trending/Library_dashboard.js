let allBooks = [];
let visibleBooks = [];

const bookList = document.getElementById("bookList");
const genreList = document.getElementById("genreList");
const sectionTitle = document.getElementById("sectionTitle");
const searchBar = document.getElementById("searchBar");

async function loadBooks(){

    try{
        const response = await fetch("/api/books");

        if (!response.ok) {
            throw new Error("Unable to retrieve books.");
        }

        allBooks = await response.json();

        //Sort books alphabetically
        allBooks.sort((a, b) =>
            a.Title.localeCompare(b.Title)
        );

        visibleBooks = allBooks;

        displayBooks(visibleBooks);
    
    }catch (error){
        console.error("Error loading books: ", error);
        bookList.textContent = "Unable to load books. ";
    }
}
function displayBooks(books){
    bookList.innerHTML = "";

    if (books.length == 0) {
        bookList.textContent ="No books found.";
        return;
    }

    books.forEach(book => {

        const card = document.createElement("div");
        card.className = "book";

        const title = document.createElement("h3");
        title.textContent = book.Title;

        const author = document.createElement("p");
        author.textContent = "Author: "+ book.Author;

        const genre = document.createElement("p");
        genre.textContent = "Genre: " + book.Genre;

        const year = document.createElement("p");
        year.textContent = "Published: " +book.Published_Year;

        const price = document.createElement("p");
        price.textContent = "Price: " + Number(book.Price).toFixed(2);

        const stock = document.createElement("p");
        
        if (book.Stock> 0) {
            stock.textContent = "Avalibale";
            stock.className = "available";
        } else {
            stock.textContent = "Out of stock";
            stock.className = "unavailable";
        }

        card.appendChild(title);
        card.appendChild(author);
        card.appendChild(genre);
        card.appendChild(year);
        card.appendChild(price);
        card.appendChild(stock);

        bookList.appendChild(card);
    });
}
searchBar.addEventListener("input", function() {

    const value = searchBar.value.trim().toLowerCase();

    const filteredBooks = visibleBooks.filter(book => {

        return (
            String(book.Title ?? "").toLowerCase().includes(value) ||
            String(book.Author ?? "").toLowerCase().includes(value) ||
            String(book.Genre ?? "").toLowerCase().includes(value)
        );
    });

    displayBooks(filteredBooks);
});

//Organizing books by genre
document.getElementById("GenresBtn").addEventListener("click", function(){

    selectionTitle.textContent = "Book Genres";

    genreList.innerHTML = "";
    bookList.innerHTML = "";
    searchBar.value = "";

    visibleBooks = allBooks;

    const genres = [...new Set(
        allBooks.map(book => book.Genre).filter(Boolean)
    )].sort();

    genres.forEach(genre => {

        const button = document.createElement("button");

        button.textContent = genre;

        button.addEventListener("click", function() {

            sectionTitle.textContent = genre + " Books";
            searchBar.value = "";

            visibleBooks = allBooks.filter(book =>
                book.Genre === genre
            );

            displayBooks(visibleBooks);
        });

        genreList.appendChild(button);
    });

    displayBooks(visibleBooks);
});

async function logout() {
    try {
        const response = await fetch("/api/logout", {
            method: "POST"
        });

        if (response.ok) {
            window.location.href = "/login";
        } else {
            alert("Logout failed.");
        }
    } catch (error) {
        console.error("Logout error:", error);
        alert("Unable to log out.");
    }
}

loadBooks();
