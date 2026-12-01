
const chatBubble = document.getElementById("chatbot_ai_target");
const chatWindow = document.getElementById("chatbot_ai_window");
const closeChat = document.getElementById("closeAiChat");


// Opening and closing the window

chatBubble.addEventListener("click", function () {

    chatWindow.hidden = !chatWindow.hidden;

});

closeChat.addEventListener("click", function () {

    chatWindow.hidden = true;

});


// Sending and displaying messages

const chatForm = document.getElementById("aiChatForm");
const questionInput = document.getElementById("aiQuestion");
const chatMessages = document.getElementById("chatbot_ai_messages");


// Display text messages

function addMessage(message, sender) {

    const messageDiv = document.createElement("div");

    messageDiv.textContent = message;

    if (sender === "user") {

        messageDiv.className = "ai_user_message";

    } else {

        messageDiv.className = "ai_assistant_message";

    }

    chatMessages.appendChild(messageDiv);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// Display database results as a table

function addResultsTable(results) {

    if (!Array.isArray(results) || results.length === 0) {
        return;
    }

    const tableContainer = document.createElement("div");

    tableContainer.className = "ai_table_container";

    const table = document.createElement("table");

    table.className = "ai_results_table";

    const columns = Object.keys(results[0]);


    // Create table header

    const thead = document.createElement("thead");

    const headerRow = document.createElement("tr");

    columns.forEach(column => {

        const th = document.createElement("th");

        th.textContent = column.replaceAll("_", " ");

        headerRow.appendChild(th);

    });

    thead.appendChild(headerRow);

    table.appendChild(thead);


    // Create table body

    const tbody = document.createElement("tbody");

    results.forEach(record => {

        const row = document.createElement("tr");

        columns.forEach(column => {

            const td = document.createElement("td");

            td.textContent = record[column] ?? "—";

            row.appendChild(td);

        });

        tbody.appendChild(row);

    });

    table.appendChild(tbody);

    tableContainer.appendChild(table);

    chatMessages.appendChild(tableContainer);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// Send the question to the Flask API

chatForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const question = questionInput.value.trim();

    if (question === "") {
        return;
    }

    const sendButton = chatForm.querySelector("button");

    if (sendButton.disabled) {
        return;
    }


    // Display the user's question

    addMessage(question, "user");

    questionInput.value = "";


    // Disable button while AI is processing

    sendButton.disabled = true;

    sendButton.textContent = "Wait...";


    try {

        // Send the question to Flask

        const response = await fetch("/api/ai-query", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                question: question
            })

        });


        // Convert the response into a JavaScript object

        const data = await response.json();

        console.log("AI response:", data);


        // Handle nested or direct API responses

        const result =
            data.answer && typeof data.answer === "object"
                ? data.answer
                : data;


        // Display the assistant's summary

        addMessage(
            typeof result.answer === "string"
                ? result.answer
                : "No response received.",
            "assistant"
        );


        // Display database results as a table

        if (
            response.ok &&
            Array.isArray(result.results) &&
            result.results.length > 0
        ) {

            addResultsTable(result.results);

        }

    } catch (error) {

        console.error(error);

        addMessage(
            "Unable to connect to the AI assistant.",
            "assistant"
        );

    } finally {

        // Enable the Send button again

        sendButton.disabled = false;

        sendButton.textContent = "Send";

        questionInput.focus();

    }

});
