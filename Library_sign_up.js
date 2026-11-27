document.getElementById("signupForm").addEventListener("submit", async function(event) {
    event.preventDefault(); // Prevent the default form submission behavior

// Get the form data
    let name = document.getElementById("Name").value;
    let email = document.getElementById("Email").value;
    let password = document.getElementById("psw").value;
    let phone = document.getElementById("Phone").value;
    let city = document.getElementById("City").value;
    let country = document.getElementById("Country").value;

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
                alert(data.message || "Sign-up successful! You can now log in.");
                window.location.href = "/login";

            } else {
                alert(data.message || "Registration failed.");
            }
        } catch (error) {
            console.error("Registration error:", error);
            alert("Unable to connect to the registration service.");
        }

});
