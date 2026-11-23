document.getElementById("loginForm").addEventListener("submit", function(event) {
    event.preventDefault();

    let username = document.getElementById("username").value.trim();

    let users = JSON.parse(localStorage.getItem("users") || "[]");

    let existingUser = users.find(user => user.username === username);

    if (existingUser) {
        alert("Username found. Authentication is not implemented yet.");
    } else {
        alert("Username not found. Please sign up first.");
        window.location.href = "Library_sign_up.html";
    }
});
