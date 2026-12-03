let allData = [];
let columns = [];

let currentTable = "Books.csv";
let editingRecord = null;
let formTable = null;

const apiEndpoints = {
    "Books.csv": "/api/books",
    "Customers.csv": "/api/customers",
    "Orders.csv": "/api/orders"
};

const searchColumn = document.getElementById("searchColumn");
const searchValue = document.getElementById("searchValue");
const crudConfig = {

    "Books.csv": {
        id: "Book_ID",

        fields: [
            ["Title", "text"],
            ["Author", "text"],
            ["Genre", "text"],
            ["Published_Year", "number"],
            ["Price", "number"],
            ["Stock", "number"]
        ]
    },

    "Customers.csv": {
        id: "Customer_ID",

        fields: [
            ["Name", "text"],
            ["Email", "email"],
            ["Phone", "tel"],
            ["City", "text"],
            ["Country", "text"]
        ]
    },

    "Orders.csv": {
        id: "Order_ID",

        fields: [
            ["Customer_ID", "number"],
            ["Book_ID", "number"],
            ["Quantity", "number"]
        ]
    }
};

 // Load records from the database
async function loadTable(filename) {

    currentTable = filename;

    allData = [];
    columns = [];

    document.getElementById("tableHead").innerHTML = "";
    document.getElementById("tableBody").innerHTML = "";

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

        const records = await response.json();

        if (currentTable !== filename) {
            return;
        }
        allData = records;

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

        if (currentTable !== filename) {
        return;
    }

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

    let actionsHeader = document.createElement("th");
    actionsHeader.textContent = "Actions";
    headerRow.appendChild(actionsHeader);
    tableHead.appendChild(headerRow);

    // No results found
    if (data.length === 0) {

        let row = document.createElement("tr");
        let cell = document.createElement("td");

        cell.colSpan = columns.length + 1;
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

        row.appendChild(createActionCell(record));
        tableBody.appendChild(row);
    });
}

// Create CRUD action buttons

function createActionCell(record) {

    const tableName = currentTable;

    const cell = document.createElement("td");

    cell.className = "action-cell";

    // Edit button

    const editButton = document.createElement("button");

    editButton.textContent = "Edit";

    editButton.className = "edit-btn";

    editButton.addEventListener("click", function () {

        openCrudForm(record, tableName);
    });

    // Delete button

    const deleteButton = document.createElement("button");

    deleteButton.textContent = "Delete";
    deleteButton.className = "delete-btn";
    deleteButton.addEventListener("click", function () {

        deleteRecord(record, tableName);
    });

    cell.append(editButton, deleteButton);

    return cell;
}
// Open the Create or Update form

function openCrudForm(record = null, tableName = currentTable) {

    editingRecord = record;

    formTable = tableName;

    const config = crudConfig[formTable];

    const fieldsContainer =
        document.getElementById("crudFields");

    fieldsContainer.innerHTML = "";

    document.getElementById("crudFormTitle").textContent =
        record ? "Edit Record" : "Add Record";

    let fields = config.fields;

    // Only quantity can be updated for orders

    if (formTable === "Orders.csv" && record) {

        fields = [
            ["Quantity", "number"]
        ];
    }

    fields.forEach(([field, type]) => {

        const label = document.createElement("label");

        label.textContent = field.replaceAll("_", " ");

        const input = document.createElement("input");

        input.type = type;

        input.name = field;

        input.required = !(
            formTable === "Customers.csv" &&
            ["Phone", "City", "Country"].includes(field)
        );

        // Numerical validation

        if (type === "number") {

            input.step = field === "Price" ? "0.01" : "1";

            input.min = [
                "Published_Year",
                "Customer_ID",
                "Book_ID",
                "Quantity"
            ].includes(field) ? "1" : "0";
        }

        // Fill existing values for UPDATE

        if (record) {

            input.value = record[field] ?? "";
        }

        label.appendChild(input);

        fieldsContainer.appendChild(label);
    });

    document.getElementById("crudModal").hidden = false;
}

// CREATE and UPDATE requests

document.getElementById("crudForm")
    .addEventListener("submit", async function (event) {

        event.preventDefault();

        const tableName = formTable;

        const config = crudConfig[tableName];

        const formData = new FormData(this);

        const data = {};

        for (const [key, value] of formData.entries()) {

            const field = config.fields.find(
                item => item[0] === key
            );

            data[key] = field[1] === "number"
                ? Number(value)
                : value;
        }

        let url = apiEndpoints[tableName];

        let method = "POST";

        // UPDATE existing record

        if (editingRecord) {

            url += "/" + editingRecord[config.id];

            method = "PATCH";
        }

        const saveButton = this.querySelector(
            'button[type="submit"]'
        );

        const cancelButton =
            document.getElementById("cancelCrudBtn");

        saveButton.disabled = true;
        cancelButton.disabled = true;

        try {

            const response = await fetch(url, {

                method: method,

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(data)
            });

            const result = await response.json();

            if (!response.ok) {

                throw new Error(
                    result.error ||
                    result.message ||
                    "Operation failed"
                );
            }

            alert(result.message);

            document.getElementById("crudModal").hidden = true;

            editingRecord = null;

            formTable = null;

            if (currentTable === tableName) {

                await loadTable(tableName);
            }

        } catch (error) {

            console.error(error);

            alert(error.message);

        } finally {

            saveButton.disabled = false;
            cancelButton.disabled = false;
        }
    });

// DELETE a database record

async function deleteRecord(record, tableName) {

    const config = crudConfig[tableName];

    const confirmed = confirm(
        "Are you sure you want to delete this record?"
    );

    if (!confirmed) {
        return;
    }

    try {

        const response = await fetch(
            apiEndpoints[tableName] + "/" + record[config.id],
            {
                method: "DELETE"
            }
        );

        const result = await response.json();

        if (!response.ok) {

            throw new Error(
                result.error ||
                result.message ||
                "Unable to delete record"
            );
        }

        alert(result.message);

        if (currentTable === tableName) {

            await loadTable(tableName);
        }

    } catch (error) {

        console.error(error);

        alert(error.message);
    }
}


// Add Record button

document.getElementById("addRecordBtn")
    .addEventListener("click", function () {

        openCrudForm();
    });


// Cancel button

document.getElementById("cancelCrudBtn")
    .addEventListener("click", function () {

        document.getElementById("crudModal").hidden = true;

        editingRecord = null;

        formTable = null;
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


// Automatically display books when page opens

loadTable("Books.csv");

