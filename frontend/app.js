// JavaScript connects the frontend and backend and helps perform CRUD operations by sending API requests to FastAPI.
// 1. Backend ka base URL (deploy karte waqt usually sirf yahi line badlegi)
const API_BASE = "http://127.0.0.1:8000";

// 2. HTML elements ke references
const eventForm = document.getElementById("event-form");
const titleInput = document.getElementById("title");
const descriptionInput = document.getElementById("description");
const venueInput = document.getElementById("venue");
const totalSeatsInput = document.getElementById("total-seats");
const messageEl = document.getElementById("message");
const eventsList = document.getElementById("events-list");

// Helper: Success ya error message dikhane ke liye
function showMessage(text, isError = false) {
    messageEl.textContent = text;
    messageEl.style.color = isError ? "#dc2626" : "#16a34a";
}

// Helper: Ek event object se card element banana (XSS-safe via textContent)
function createEventCard(event) {
    const card = document.createElement("div");
    card.className = "event-card";

    const title = document.createElement("h3");
    title.textContent = event.title;
    card.appendChild(title);

    if (event.description) {
        const desc = document.createElement("p");
        desc.textContent = event.description;
        card.appendChild(desc);
    }

    const venue = document.createElement("p");
    venue.textContent = `Venue: ${event.venue}`;
    card.appendChild(venue);

    const seats = document.createElement("p");
    seats.textContent = `Seats: ${event.available_seats} / ${event.total_seats}`;
    card.appendChild(seats);

    return card;
}

// 3. Backend se saare events fetch karke display karna (GET /events)
async function loadEvents() {
    try {
        const response = await fetch(`${API_BASE}/events`);

        // fetch() HTTP 404/500 pe error throw nahi karta, isliye yeh check zaroori hai
        if (!response.ok) {
            throw new Error(`Failed to load events (HTTP ${response.status})`);
        }

        const events = await response.json();

        // Purani list clear karo taaki duplicate cards na banein
        eventsList.innerHTML = "";

        if (events.length === 0) {
            const emptyText = document.createElement("p");
            emptyText.textContent = "No events yet. Create your first event above!";
            eventsList.appendChild(emptyText);
            return;
        }

        events.forEach((event) => {
            eventsList.appendChild(createEventCard(event));
        });
    } catch (error) {
        console.error("Error loading events:", error);
        eventsList.innerHTML = "";
        showMessage("Could not load events. Check if the FastAPI server is running.", true);
    }
}

// 4. Form submit hone par naya event backend ko bhejna (POST /events)
eventForm.addEventListener("submit", async (e) => {
    // Browser ka default page reload behavior rokna
    e.preventDefault();

    const payload = {
        title: titleInput.value.trim(),
        description: descriptionInput.value.trim() || null, // Khali string ki jagah null
        venue: venueInput.value.trim(),
        total_seats: Number(totalSeatsInput.value), // Input value string hoti hai
    };

    try {
        const response = await fetch(`${API_BASE}/events`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify(payload),
        });

        if (!response.ok) {
            const errorData = await response.json().catch(() => null);
            let errorMessage = `Failed to create event (HTTP ${response.status})`;

            // FastAPI 422 validation errors array mein deta hai; HTTPException string mein
            if (errorData && errorData.detail) {
                errorMessage = Array.isArray(errorData.detail)
                    ? errorData.detail.map((err) => err.msg).join(", ")
                    : errorData.detail;
            }

            showMessage(errorMessage, true);
            return;
        }

        showMessage("Event created successfully!");
        eventForm.reset();
        await loadEvents(); // List turant refresh hogi bina browser reload ke
    } catch (error) {
        console.error("Error creating event:", error);
        showMessage("Network or CORS error. Check browser console (F12).", true);
    }
});

// 5. Page khulte hi events load karo
loadEvents();