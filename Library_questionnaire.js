document.getElementById("genreForm").addEventListener("submit", function(event) {
    event.preventDefault();

    let selectedGenres = [];

    let checkboxes = document.querySelectorAll(
        'input[name="genre"]:checked'
    );

    checkboxes.forEach(function(checkbox) {
        selectedGenres.push(checkbox.value);
    });

    if (selectedGenres.length === 0) {
        alert("Please select at least one genre.");
    } else {
        localStorage.setItem("preferredGenres", JSON.stringify(selectedGenres));

        alert("Your preferences have been saved!");

        window.location.href = "Library_index.html";
    }
});
