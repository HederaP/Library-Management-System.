document.getElementById("signupForm").addEventListener("submit", async function(event) {
    event.preventDefault(); // Prevent the default form submission behavior

// Get the form data
    let name = document.getElementById("Name").value;
    let email = document.getElementById("Email").value;
    let password = document.getElementById("psw").value;
    let phone = document.getElementById("Phone").value;
    let city = document.getElementById("City").value;
    let country = document.getElementById("Country").value;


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
            email: email,
            password: password,
            phone: phone,
            city: city,
            country: country
        };

        try {
            const response = await fetch("/api/register", {
                method: "POST",
                headers: {
                    "Content-type": "application/json"
                },
                body: JSON.stringify(newUser)
            });

            const data = await response.json();

            if (response.ok) {
                users.push(newUser);
                localStorage.setItem("users", JSON.stringify(users));
                alert(data.message || "Sign-up successful! You can now log in.");
                window.location.href = "/login";
            } else {
                alert(data.message || "Registration failed.");
            }
        } catch (error) {
            console.error("Registration error:", error);
            alert("Unable to connect to the registration service.");
        }
    }


});
