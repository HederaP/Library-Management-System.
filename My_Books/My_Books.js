
let myBooks = [];
let currentFilter = "All Books";


// 1. Retrieve the user's saved books

async function loadMyBooks() {

    try {

        const response = await fetch("/api/my-books");

        if (!response.ok) {
            throw new Error("Unable to load personal books");
        }

        myBooks = await response.json();

        // Sort alphabetically
        myBooks.sort(
            (a, b) => a.Title.localeCompare(b.Title)
        );

        displayMyBooks();
        updateStatistics();

    } catch (error) {

        console.error(error);

        document.getElementById("myBookList").textContent =
            "Unable to load your books.";
    }
}


// 2. Determine reading status

function getReadingStatus(progress) {

    if (progress === 0) {
        return "Not Started";
    }

    if (progress === 100) {
        return "Finished";
    }

    return "Reading It";
}


// 3. Determine reading status color

function getStatusClass(progress) {

    if (progress === 0) {
        return "not-started";
    }

    if (progress === 100) {
        return "finished";
    }

    return "reading";
}


// 4. Display saved books

function displayMyBooks() {

    const bookList = document.getElementById("myBookList");

    bookList.innerHTML = "";

    const filteredBooks = myBooks.filter(book =>

        currentFilter === "All Books" ||

        getReadingStatus(book.Reading_Progress) === currentFilter

    );

    filteredBooks.forEach(book => {

        const card = document.createElement("div");
        card.className = "book";

        // Title

        const title = document.createElement("h3");
        title.textContent = book.Title;

        // Author

        const author = document.createElement("p");
        author.textContent = "Author: " + book.Author;

        // Genre

        const genre = document.createElement("p");
        genre.textContent = "Genre: " + book.Genre;

        // Publication year

        const year = document.createElement("p");
        year.textContent = "Published: " + book.Published_Year;

        // Price

        const price = document.createElement("p");
        price.textContent =
            "Price: €" + Number(book.Price).toFixed(2);

        // Reading progress label

        const progressLabel = document.createElement("p");
        progressLabel.textContent = "Reading Progress";

        // Percentage

        const percentage = document.createElement("p");
        percentage.className = "percentage";
        percentage.textContent = book.Reading_Progress + "%";

        // Reading progress slider

        const slider = document.createElement("input");

        slider.type = "range";
        slider.min = 0;
        slider.max = 100;
        slider.step = 1;
        slider.value = book.Reading_Progress;
        slider.className = "progress-slider";

        slider.setAttribute(
            "aria-label",
            "Reading progress for " + book.Title
        );

        // Reading status

        const status = document.createElement("p");

        status.textContent =
            getReadingStatus(book.Reading_Progress);

        status.className =
            getStatusClass(book.Reading_Progress);

        // Update percentage while moving the slider

        slider.addEventListener("input", function () {

            const progress = Number(this.value);

            percentage.textContent = progress + "%";

            status.textContent = getReadingStatus(progress);

            status.className = getStatusClass(progress);

        });

        // Save progress when the slider is released

        slider.addEventListener("change", async function () {

            this.disabled = true;

            await updateProgress(
                book.Reading_ID,
                Number(this.value)
            );

            this.disabled = false;

        });

        // Create Remove Book button

        const removeButton = document.createElement("button");

        removeButton.textContent = "Remove Book";

        removeButton.className = "remove-btn";

        removeButton.addEventListener("click", async function () {

            const confirmed = confirm(
                "Are you sure you want to remove this book?"
            );

            if (confirmed) {
                await deleteMyBook(book.Reading_ID);
            }
        });

        // Add elements to the card

        card.append(
            title,
            author,
            genre,
            year,
            price,
            progressLabel,
            percentage,
            slider,
            status,
            removeButton
        );

        bookList.appendChild(card);
    });
    

    if (filteredBooks.length === 0) {

        bookList.textContent = "No books in this category.";

    }
}


// Save reading progress in SQLite
async function updateProgress(readingId, progress) {

    try {

        const response = await fetch(
            "/api/my-books/" + readingId,
            {
                method: "PATCH",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    Reading_Progress: progress
                })
            }
        );

        if (!response.ok) {
            throw new Error("Unable to update progress");
        }

        const book = myBooks.find(
            b => b.Reading_ID === readingId
        );

        if (book) {

            book.Reading_Progress = progress;

            book.Reading_Status =
                getReadingStatus(progress);
        }

        updateStatistics();
        displayMyBooks();

    } catch (error) {

        console.error(error);

        alert("Unable to save reading progress.");

        await loadMyBooks();
    }
}
//Create the Delete function

async function deleteMyBook(readingId) {
    
    try{
        const response = await fetch(
            "/api/my-books/" + readingId,
            {
                method: "DELETE"
            }
        );

        if (response.ok) {
            throw new Error("Unable to remove book");
        }

        myBooks = myBooks.filter(
            book => book.Reading_ID !== readingId
        );

        updateStatistics();

        displayMyBooks();

    }catch (error) {

        console.error(error)

        alert("Unable to remove book.");

        await loadMyBooks();
    }
}

// Update reading statistics

function updateStatistics() {

    document.getElementById("totalCount").textContent =
        myBooks.length;

    document.getElementById("notStartedCount").textContent =
        myBooks.filter(
            book => book.Reading_Progress === 0
        ).length;

    document.getElementById("readingCount").textContent =
        myBooks.filter(
            book => book.Reading_Progress > 0 &&
                    book.Reading_Progress < 100
        ).length;

    document.getElementById("finishedCount").textContent =
        myBooks.filter(
            book => book.Reading_Progress === 100
        ).length;
}


// Filter books by reading status
document.querySelectorAll("[data-status]")
    .forEach(button => {

        button.addEventListener("click", function () {

            currentFilter = this.dataset.status;

            displayMyBooks();

        });

    });


// 8. Load saved books when the page opens

loadMyBooks();
