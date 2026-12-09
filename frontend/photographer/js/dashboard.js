
/*
 * AI Wedding - Photographer Dashboard
 *
 * Features:
 * 1. Verify photographer authentication
 * 2. Load photographer profile
 * 3. Retrieve photographer events
 * 4. Calculate dashboard statistics
 * 5. Create events
 * 6. Logout
 */

import {
    apiRequest,
    clearAuthToken
} from "../../shared/js/api.js";

import {
    showAlert,
    hideElement,
    showElement,
    formatDate,
    setButtonLoading
} from "../../shared/js/utils.js";


/* =========================================
   1. DOM ELEMENTS
   ========================================= */

const alertContainer = document.querySelector("#alert-container");

const eventsContainer = document.querySelector("#events-container");

const eventsLoading = document.querySelector("#events-loading");

const emptyEvents = document.querySelector("#empty-events");

const eventFormContainer = document.querySelector(
    "#event-form-container"
);

const eventForm = document.querySelector("#event-form");

const createEventButton = document.querySelector(
    "#create-event-button"
);


/* =========================================
   2. AUTHENTICATION VERIFICATION
   ========================================= */

async function verifyPhotographer() {

    try {

        const user = await apiRequest("/users/me", {
            auth: "photographer"
        });

        if (user.role !== "photographer") {

            throw new Error("Photographer access required.");

        }

        document.querySelector("#photographer-name").textContent =
            user.name;

        return true;

    } catch (error) {

        clearAuthToken("photographer");

        window.location.href =
            "/frontend/photographer/login.html";

        return false;

    }

}


/* =========================================
   3. LOAD PHOTOGRAPHER EVENTS
   ========================================= */

let photographerEvents = [];


async function loadEvents() {

    showElement(eventsLoading);

    hideElement(emptyEvents);

    eventsContainer.replaceChildren();

    try {

        // Retrieve all events belonging to this photographer.
        photographerEvents = await apiRequest("/events/", {
            auth: "photographer"
        });


        // Retrieve photos belonging to each event.
        const eventsWithPhotos = await Promise.all(

            photographerEvents.map(async (event) => {

                const photos = await apiRequest(
                    `/photos/event/${event.id}`,
                    {
                        auth: "photographer"
                    }
                );

                return {
                    ...event,
                    photos
                };

            })

        );


        // Calculate statistics.
        updateStatistics(eventsWithPhotos);

        // Display event cards.
        displayEvents(eventsWithPhotos);


    } catch (error) {

        console.error("Dashboard loading error:", error);

        showAlert(
            alertContainer,
            error.message || "Unable to load dashboard data.",
            "danger"
        );

    } finally {

        hideElement(eventsLoading);

    }

}


/* =========================================
   4. UPDATE DASHBOARD STATISTICS
   ========================================= */

function updateStatistics(events) {

    const totalEvents = events.length;

    const totalPhotos = events.reduce(
        (total, event) => total + event.photos.length,
        0
    );

    const processingEvents = events.filter(
        event => [
            "processing",
            "upload_pending"
        ].includes(event.gallery_status)
    ).length;

    const readyEvents = events.filter(
        event => event.gallery_status === "ready"
    ).length;


    document.querySelector("#total-events").textContent =
        totalEvents;

    document.querySelector("#total-photos").textContent =
        totalPhotos;

    document.querySelector("#processing-events").textContent =
        processingEvents;

    document.querySelector("#ready-events").textContent =
        readyEvents;

}


/* =========================================
   5. DISPLAY EVENT CARDS
   ========================================= */


function displayEvents(events) {

    eventsContainer.replaceChildren();

    if (events.length === 0) {
        showElement(emptyEvents);
        return;
    }

    hideElement(emptyEvents);

    // Sample thumbnails used for visual presentation.
    const eventImages = [
        "/frontend/photographer/assets/event-wedding-01.jpeg",
        "/frontend/photographer/assets/event-wedding-02.jpeg",
        "/frontend/photographer/assets/event-wedding-03.jpeg"
    ];

    events.forEach((event, index) => {

        const column = document.createElement("div");
        column.className = "col-12 col-md-6 col-lg-4";

        const card = document.createElement("div");
        card.className = "card h-100 event-card";

        // Event thumbnail.
        const thumbnail = document.createElement("img");

        thumbnail.className = "event-card-image";
        thumbnail.src = eventImages[index % eventImages.length];
        thumbnail.alt = "Decorative wedding event preview";
        thumbnail.loading = "lazy";

        // Event name.
        const title = document.createElement("h3");
        title.className = "card-title";
        title.textContent = event.event_name;

        // Event date.
        const date = document.createElement("p");
        date.className = "text-muted";
        date.textContent = event.event_date
            ? formatDate(event.event_date, {
                hour: "2-digit",
                minute: "2-digit"
            })
            : "Date not specified";

        // Photo count.
        const photoCount = document.createElement("p");
        photoCount.textContent =
            `Total Photos: ${event.photos.length}`;

        // Gallery status.
        const status = document.createElement("span");

        const statusClasses = {
            ready: "status-ready",
            processing: "status-processing",
            upload_pending: "status-pending",
            created: "status-pending",
            failed: "status-failed"
        };

        status.className =
            `status-badge ${statusClasses[event.gallery_status] || "status-pending"}`;

        status.textContent =
            String(event.gallery_status || "unknown")
                .replaceAll("_", " ")
                .toUpperCase();

        // Manage event button.
        const manageButton = document.createElement("a");

        manageButton.className = "btn btn-primary mt-2";
        manageButton.textContent = "Manage Event";

        manageButton.href =
            `/frontend/photographer/event-details.html?id=${encodeURIComponent(event.id)}`;

        card.append(
            thumbnail,
            title,
            date,
            photoCount,
            status,
            manageButton
        );

        column.appendChild(card);
        eventsContainer.appendChild(column);

    });

}


/* =========================================
   6. CREATE NEW EVENT
   ========================================= */

if (eventForm) {

    eventForm.addEventListener("submit", async (event) => {

        event.preventDefault();

        const eventName = document.querySelector(
            "#event-name"
        ).value.trim();

        const eventDateValue = document.querySelector(
            "#event-date"
        ).value;


        // Prepare event data.
        const eventData = {
            event_name: eventName
        };


        // Convert local date/time to ISO format.
        if (eventDateValue) {

            const selectedDate = new Date(eventDateValue);

            if (Number.isNaN(selectedDate.getTime())) {

                showAlert(
                    alertContainer,
                    "Please enter a valid event date.",
                    "danger"
                );

                return;

            }

            eventData.event_date = selectedDate.toISOString();

        }


        setButtonLoading(
            createEventButton,
            true,
            "Creating event..."
        );


        try {

            const response = await apiRequest(
                "/events/",
                {
                    method: "POST",
                    body: eventData,
                    auth: "photographer"
                }
            );


            showAlert(
                alertContainer,
                `Event "${response.event_name}" created successfully.`,
                "success"
            );


            eventForm.reset();

            hideElement(eventFormContainer);

            await loadEvents();


        } catch (error) {

            console.error("Event creation error:", error);

            showAlert(
                alertContainer,
                error.message || "Unable to create event.",
                "danger"
            );

        } finally {

            setButtonLoading(
                createEventButton,
                false
            );

        }

    });

}


/* =========================================
   7. TOGGLE EVENT FORM
   ========================================= */

document.querySelector(
    "#toggle-event-form"
).addEventListener("click", () => {

    eventFormContainer.classList.toggle("hidden");

});


document.querySelector(
    "#cancel-event-button"
).addEventListener("click", () => {

    eventForm.reset();

    hideElement(eventFormContainer);

});


/* =========================================
   8. REFRESH DASHBOARD
   ========================================= */

document.querySelector(
    "#refresh-events-button"
).addEventListener("click", loadEvents);


/* =========================================
   9. LOGOUT
   ========================================= */

document.querySelector(
    "#logout-button"
).addEventListener("click", () => {

    clearAuthToken("photographer");

    window.location.href =
        "/frontend/photographer/login.html";

});


/* =========================================
   10. INITIALIZE DASHBOARD
   ========================================= */

async function initializeDashboard() {

    const authenticated = await verifyPhotographer();

    if (!authenticated) {
        return;
    }

    await loadEvents();

}


initializeDashboard();
