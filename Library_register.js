document.getElementById("loginform").addEventListener("submit", async function(event){
    event.preventDefault();

    let username = document.getElementById("username").value.trim();
    let password = document.getElementById("password").value;

    try{
        const response = await fetch("/api/login",{
            methods: "POST",

            headers: {
                "Content-type":"Application/json"
            },
            body:JSON.stringify({
                username: username,
                password: password
            })
        });

        const data = await response.json();

        if (response.ok){
            alert(data.message);

            if (data.is_admin) {
                window.location.href = "/admin";
            } else {
                window.location.href = "/dashboard";
            }

        } else {
            alert(data.message);
        }

    } catch (error) {
        console.error(error);
        alert("Unable to connect to the server.");
    }
});

