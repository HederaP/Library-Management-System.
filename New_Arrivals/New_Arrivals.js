const booksContainer = document.getElementById(
    "newArrivalsContainer"
);

const bookCount = document.getElementById("bookCount");


async function loadNewArrivals() {

    try {

        const response = await fetch(
            "/api/books/new-arrivals"
        );

        if (!response.ok) {
            throw new Error("Unable to retrieve books.");
        }

        const books = await response.json();

        booksContainer.replaceChildren();

        bookCount.textContent =
            `Total New Arrivals: ${books.length}`;

        // Check whether new books exist

        if (books.length === 0) {

            const message = document.createElement("div");

            message.className = "empty-message";

            message.textContent =
                "No new books have been added in the last 30 days.";

            booksContainer.appendChild(message);

            return;
        }
        // Display each new book

        books.forEach(book => {

            const card = document.createElement("div");

            card.className = "book-card";


            const newLabel = document.createElement("span");

            newLabel.className = "new-label";

            newLabel.textContent = "NEW ARRIVAL";

            card.appendChild(newLabel);


            const title = document.createElement("h3");

            title.textContent = book.Title;

            card.appendChild(title);


            const details = [
                `Author: ${book.Author}`,
                `Genre: ${book.Genre}`,
                `Published: ${book.Published_Year}`,
                `Price: ${book.Price}`,
                `Stock: ${book.Stock}`,
                `Added: ${book.Date_Added}`
            ];


            details.forEach(detail => {

                const paragraph = document.createElement("p");

                paragraph.textContent = detail;

                card.appendChild(paragraph);

            });

            booksContainer.appendChild(card);

        });

    } catch (error) {

        console.error(error);

        booksContainer.textContent =
            "Unable to load new arrivals.";

    }
}
loadNewArrivals();