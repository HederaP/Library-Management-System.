document.getElementById("signupForm").addEventListener("submit", function(event) {
    event.preventDefault(); // Prevent the default form submission behavior

// Get the form data
    let name = document.getElementById("Name").value;
    let surname = document.getElementById("Surname").value;
    let username = document.getElementById("Username").value;
    let yearOfBirth = document.getElementById("YearOfBirth").value;
    let email = document.getElementById("Email").value;
    let password = document.getElementById("psw").value;

    let users = JSON.parse(localStorage.getItem("users")) || [];

// Check if the username already exists
    let existingUser = users.find(user => user.email === email);

    if (existingUser) {
        alert("This email is already registered. Please use a different email.");
        //window.location.href = "Library_sign_up.html"; // Redirect to the sign-up page
        window.location.href = "Library_questionnaire.html";
    } else {
        // Create a new user object
        let newUser = {
            name: name,
            surname: surname,
            username: username,
            yearOfBirth: yearOfBirth,
            email: email,
            password: password
        };

        users.push(newUser); // Add the new user to the users array

        localStorage.setItem("users", JSON.stringify(users)); // Save the updated users array to localStorage

        alert("Sign-up successful! You can now log in.");
        window.location.href = "Library_login.html"; // Redirect to the new page
    }   

});
