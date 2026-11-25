
let allData = [];
let columns = [];

const apiEndpoints = {
    "Books.csv": "/api/books",
    "Customers.csv": "/api/customers",
    "Orders.csv": "/api/orders"
};

const searchColumn = document.getElementById("searchColumn");
const searchValue = document.getElementById("searchValue");


 // Load records from the database
async function loadTable(filename) {

    let title = filename.replace(".csv", "");

    if (title === "Books") {
        title = "Book Products";
    }

    document.getElementById("tableTitle").textContent = title;
    document.getElementById("totalRecords").textContent = "Loading...";

    searchValue.value = "";
    searchValue.type = "text";
    searchColumn.innerHTML = "";

    try {

        const response = await fetch(apiEndpoints[filename]);

        if (!response.ok) {
            throw new Error("HTTP error: " + response.status);
        }

        allData = await response.json();

        columns = allData.length > 0
            ? Object.keys(allData[0])
            : [];

        document.getElementById("totalRecords").textContent =
            allData.length;

        // Create dropdown options
        createColumnOptions();

        // Show all records
        displayTable(allData);

    } catch (error) {

        console.error("API error:", error);

        allData = [];
        columns = [];

        searchColumn.innerHTML = "";

        document.getElementById("totalRecords").textContent = "0";

        displayTable([]);

        alert("Error loading " + filename);
    }
}


// Create dropdown from CSV columns
function createColumnOptions() {

    searchColumn.innerHTML =
        '<option value="">Select a column</option>';

    columns.forEach(column => {
        let option = document.createElement("option");

        option.value = column;
        option.textContent = column;

        searchColumn.appendChild(option);
    });
}

// Change input type depending on column
searchColumn.addEventListener("change", function() {

    let selectedColumn = this.value;

    const numericColumns = [
        "Book_ID",
        "Customer_ID",
        "Order_ID",
        "Quantity",
        "Published_Year",
        "Price",
        "Stock",
        "Total_Amount"
    ];

    searchValue.value = "";

    if (numericColumns.includes(selectedColumn)) {
        searchValue.type = "number";
        searchValue.step = "any";
        searchValue.placeholder = "Enter numeric value...";
    } else {
        searchValue.type = "text";
        searchValue.placeholder = "Enter " + selectedColumn + "...";
    }
});

// Search selected column
document.getElementById("searchButton").addEventListener("click", function() {

    let selectedColumn = searchColumn.value;
    let value = searchValue.value.trim().toLowerCase();

    if (!selectedColumn) {
        alert("Please select a column first.");
        return;
    }

    if (value === "") {
        alert("Please enter a search value.");
        return;
    }

    let filteredData = allData.filter(record => {

        let cellValue = String(
            record[selectedColumn] ?? ""
        ).trim().toLowerCase();

        // Exact match for numeric fields
        if (searchValue.type === "number") {
            return Number(cellValue) === Number(value) &&
                   cellValue !== "";
        }

        // Partial match for text fields
        return cellValue.includes(value);
    });

    displayTable(filteredData);
});

// Reset search
document.getElementById("resetButton").addEventListener("click", function() {

    searchColumn.value = "";
    searchValue.value = "";
    searchValue.type = "text";

    displayTable(allData);
});

// Display table
function displayTable(data) {

    let tableHead = document.getElementById("tableHead");
    let tableBody = document.getElementById("tableBody");

    tableHead.innerHTML = "";
    tableBody.innerHTML = "";

    // Create headings
    let headerRow = document.createElement("tr");

    columns.forEach(column => {
        let th = document.createElement("th");
        th.textContent = column;
        headerRow.appendChild(th);
    });

    tableHead.appendChild(headerRow);

    // No results found
    if (data.length === 0) {

        let row = document.createElement("tr");
        let cell = document.createElement("td");

        cell.colSpan = columns.length || 1;
        cell.textContent = "This is not found!";
        cell.style.textAlign = "center";
        cell.style.padding = "25px";

        row.appendChild(cell);
        tableBody.appendChild(row);

        return;
    }

    // Create table rows
    data.forEach(record => {

        let row = document.createElement("tr");

        columns.forEach(column => {

            let td = document.createElement("td");

            td.textContent = record[column] ?? "";

            row.appendChild(td);
        });

        tableBody.appendChild(row);
    });
}

// Automatically display books when page opens
loadTable("Books.csv");

