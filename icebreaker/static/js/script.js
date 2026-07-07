// ======================================
// ELEMENTS
// ======================================

const eventInput = document.getElementById("event");
const generateBtn = document.getElementById("generateBtn");
const loading = document.getElementById("loading");

const questions = document.getElementById("questions");
const activities = document.getElementById("activities");
const games = document.getElementById("games");

const copyBtn = document.getElementById("copyBtn");
const downloadBtn = document.getElementById("downloadBtn");
const resetBtn = document.getElementById("resetBtn");


// ======================================
// GENERATE
// ======================================

generateBtn.addEventListener("click", async () => {

    const event = eventInput.value.trim();

    if (!event) {
        alert("Please enter an event.");
        return;
    }

    loading.style.display = "block";

    questions.innerHTML = "";
    activities.innerHTML = "";
    games.innerHTML = "";

    try {

        const response = await fetch(generateUrl, {

            method: "POST",

            headers: {

                "Content-Type": "application/json",

                "X-CSRFToken": getCookie("csrftoken")

            },

            body: JSON.stringify({
                event: event
            })

        });

        const data = await response.json();

        loading.style.display = "none";

        if (!data.success) {
            alert(data.message);
            return;
        }

        data.questions.forEach(item => {
            questions.innerHTML += `<li>${item}</li>`;
        });

        data.activities.forEach(item => {
            activities.innerHTML += `<li>${item}</li>`;
        });

        data.games.forEach(item => {
            games.innerHTML += `<li>${item}</li>`;
        });

    }

    catch (error) {

        loading.style.display = "none";

        console.error(error);

        alert("Something went wrong.");

    }

});

// ======================================
// COPY
// ======================================

copyBtn.addEventListener("click", async () => {

    const text =

`Fun Questions

${questions.innerText}

Activities

${activities.innerText}

Team Games

${games.innerText}`;

    try {

        await navigator.clipboard.writeText(text);

        alert("Copied Successfully!");

    }

    catch (err) {

        alert("Copy Failed");

    }

});

// ======================================
// DOWNLOAD PDF
// ======================================

downloadBtn.addEventListener("click", () => {

    const q = [...questions.querySelectorAll("li")]
        .map(li => li.textContent)
        .join("|");

    const a = [...activities.querySelectorAll("li")]
        .map(li => li.textContent)
        .join("|");

    const g = [...games.querySelectorAll("li")]
        .map(li => li.textContent)
        .join("|");

    window.location.href =
        `${downloadUrl}?questions=${encodeURIComponent(q)}&activities=${encodeURIComponent(a)}&games=${encodeURIComponent(g)}`;

});

// ======================================
// RESET
// ======================================

resetBtn.addEventListener("click", () => {

    eventInput.value = "";

    questions.innerHTML = "";

    activities.innerHTML = "";

    games.innerHTML = "";

});

// ======================================
// CSRF TOKEN
// ======================================

function getCookie(name) {

    let cookieValue = null;

    if (document.cookie && document.cookie !== "") {

        const cookies = document.cookie.split(";");

        for (let i = 0; i < cookies.length; i++) {

            const cookie = cookies[i].trim();

            if (cookie.startsWith(name + "=")) {

                cookieValue = decodeURIComponent(
                    cookie.substring(name.length + 1)
                );

                break;

            }

        }

    }

    return cookieValue;

}