const chatBubble = document.getElementById("chatbot_ai_target");
const chatWindow = document.getElementById("chatbot_ai_window");
const closeChat = document.getElementById("closeAiChat");

//Opening and closing the window

chatBubble.addEventListener("click", function () {
    //Gives boolean value
    chatWindow.hidden = !chatWindow.hidden;
});

closeChat.addEventListener("click", function(){

    chatWindow.hidden = true;
});

//Sending and displaying messages

const chatForm = document.getElementById("aiChatForm");
const questionInput = document.getElementById("aiQuestion");
const chatMessages = document.getElementById("chatbot_ai_messages");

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

chatForm.addEventListener("submit", function (event) {

    event.preventDefault();

    const question = questionInput.value.trim();

    if (question === "") {
        return;
    }

    addMessage(question, "user");

    questionInput.value = "";

    addMessage(
        "Your question has been received.",
        "assistant"
    );

});