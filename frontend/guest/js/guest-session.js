
/*
 * AI Wedding - Guest Session Management
 *
 * Responsibilities:
 * 1. Read event public code from URL.
 * 2. Prepare the guest landing page.
 * 3. Create an anonymous guest session.
 * 4. Store guest authentication information.
 * 5. Navigate to selfie upload.
 */

import {
    apiRequest,
    setAuthToken
} from "../../shared/js/api.js";

import {
    showAlert,
    setButtonLoading
} from "../../shared/js/utils.js";


/* =========================================
   1. DOM ELEMENTS
   ========================================= */

const eventCodeElement =
    document.querySelector("#event-code");

const alertContainer =
    document.querySelector("#alert-container");

const startSearchButton =
    document.querySelector("#start-search-button");


/* =========================================
   2. READ EVENT PUBLIC CODE
   ========================================= */

const urlParams = new URLSearchParams(
    window.location.search
);

const publicCode = urlParams.get("code");


/* =========================================
   3. INITIALIZE GUEST LANDING PAGE
   ========================================= */

function initializeGuestPage() {

    // Check whether an event code exists.
    if (!publicCode || !publicCode.trim()) {

        eventCodeElement.textContent =
            "No event code provided.";

        showAlert(
            alertContainer,
            "Please scan a valid wedding event QR code.",
            "danger"
        );

        startSearchButton.disabled = true;

        return;
    }

    // Display the event code.
    eventCodeElement.textContent =
        `Event Code: ${publicCode.trim()}`;

    // Enable the button.
    startSearchButton.disabled = false;
}


/* =========================================
   4. CREATE GUEST SESSION
   ========================================= */

async function startGuestSession() {

    if (!publicCode || !publicCode.trim()) {

        showAlert(
            alertContainer,
            "Invalid event code.",
            "danger"
        );

        return;
    }

    setButtonLoading(
        startSearchButton,
        true,
        "Starting..."
    );

    try {

        // Create a guest session using the public code.
        const response = await apiRequest(
            `/guest-sessions/${encodeURIComponent(publicCode.trim())}`,
            {
                method: "POST"
            }
        );


        // Validate the backend response.
        if (
            !response ||
            !response.id ||
            !response.access_token
        ) {

            throw new Error(
                "Invalid guest session response from server."
            );
        }


        // Store the guest access token.
        setAuthToken(
            "guest",
            response.access_token
        );


        // Store the guest session ID.
        sessionStorage.setItem(
            "guest_session_id",
            String(response.id)
        );


        // Store the associated event ID.
        sessionStorage.setItem(
            "guest_event_id",
            String(response.event_id)
        );


        // Navigate to selfie upload.
        window.location.href =
            `/frontend/guest/upload-selfie.html?session_id=${encodeURIComponent(response.id)}`;

    } catch (error) {

        console.error(
            "Guest session creation error:",
            error
        );

        showAlert(
            alertContainer,
            error.message || "Unable to start your photo search.",
            "danger"
        );

        setButtonLoading(
            startSearchButton,
            false
        );
    }
}


/* =========================================
   5. START BUTTON EVENT
   ========================================= */

startSearchButton.addEventListener(
    "click",
    startGuestSession
);


/* =========================================
   6. INITIALIZE PAGE
   ========================================= */

initializeGuestPage();
