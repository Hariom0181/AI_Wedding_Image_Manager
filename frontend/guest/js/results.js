
/*
 * AI Wedding - Guest Results
 *
 * Responsibilities:
 * 1. Authenticate the guest session.
 * 2. Retrieve matching photo information.
 * 3. Fetch protected wedding photographs.
 * 4. Display photographs and similarity scores.
 * 5. Allow guests to download matched photographs.
 */

import {
    apiRequest
} from "../../shared/js/api.js";

import {
    showAlert,
    showElement,
    hideElement,
    formatFileSize
} from "../../shared/js/utils.js";


/* =========================================
   1. DOM ELEMENTS
   ========================================= */

const resultsCount =
    document.querySelector("#results-count");

const alertContainer =
    document.querySelector("#alert-container");

const loadingSection =
    document.querySelector("#results-loading");

const resultsSection =
    document.querySelector("#results-section");

const photosContainer =
    document.querySelector("#photos-container");

const emptyResults =
    document.querySelector("#empty-results");

const errorContainer =
    document.querySelector("#error-container");

const errorMessage =
    document.querySelector("#error-message");

const retryButton =
    document.querySelector("#retry-button");


/* =========================================
   2. SESSION INFORMATION
   ========================================= */

const urlParams = new URLSearchParams(
    window.location.search
);

const sessionIdFromURL =
    urlParams.get("session_id");

const storedSessionId =
    sessionStorage.getItem("guest_session_id");

const sessionId =
    sessionIdFromURL || storedSessionId;


/* =========================================
   3. IMAGE URL MANAGEMENT
   ========================================= */

const objectURLs = new Set();

function createObjectURL(blob) {

    const objectURL = URL.createObjectURL(blob);

    objectURLs.add(objectURL);

    return objectURL;
}

function revokeObjectURLs() {

    objectURLs.forEach(url => {
        URL.revokeObjectURL(url);
    });

    objectURLs.clear();
}

window.addEventListener(
    "beforeunload",
    revokeObjectURLs
);


/* =========================================
   4. INITIALIZE PAGE
   ========================================= */

function initializePage() {

    if (!sessionId) {

        showError(
            "Guest session information is missing. Please scan the event QR code again."
        );

        return false;
    }

    if (
        storedSessionId &&
        sessionIdFromURL &&
        String(storedSessionId) !== String(sessionIdFromURL)
    ) {

        showError(
            "The guest session does not match. Please start again using the event QR code."
        );

        return false;
    }

    if (!storedSessionId) {

        sessionStorage.setItem(
            "guest_session_id",
            String(sessionId)
        );
    }

    return true;
}


/* =========================================
   5. DISPLAY ERROR
   ========================================= */

function showError(message) {

    hideElement(loadingSection);
    hideElement(resultsSection);
    hideElement(emptyResults);

    errorMessage.textContent = message;

    showElement(errorContainer);
}


/* =========================================
   6. FORMAT SIMILARITY
   ========================================= */

function formatSimilarity(similarity) {

    const score = Number(similarity);

    if (!Number.isFinite(score)) {
        return "Not available";
    }

    const percentage =
        score <= 1
            ? score * 100
            : score;

    return `${percentage.toFixed(2)}%`;
}


/* =========================================
   7. FETCH PROTECTED PHOTO
   ========================================= */

async function fetchPhotoImage(photoId) {

    return await apiRequest(
        `/guest-sessions/${sessionId}/matches/${photoId}/image`,
        {
            method: "GET",
            auth: "guest",
            responseType: "blob"
        }
    );
}


/* =========================================
   8. DOWNLOAD PHOTO
   ========================================= */

async function downloadPhoto(photoId, filename, button) {

    const originalText = button.textContent;

    button.disabled = true;
    button.textContent = "Downloading...";

    try {

        const blob = await fetchPhotoImage(photoId);

        const objectURL = createObjectURL(blob);

        const link = document.createElement("a");

        link.href = objectURL;

        link.download =
            filename || `wedding-photo-${photoId}.jpg`;

        document.body.appendChild(link);

        link.click();

        link.remove();

        URL.revokeObjectURL(objectURL);

        objectURLs.delete(objectURL);

    } catch (error) {

        console.error(
            "Photo download error:",
            error
        );

        showAlert(
            alertContainer,
            `Unable to download photo ${photoId}. Please try again.`,
            "danger"
        );

    } finally {

        button.disabled = false;
        button.textContent = originalText;
    }
}


/* =========================================
   9. CREATE PHOTO CARD
   ========================================= */

function createPhotoCard(match) {

    const card = document.createElement("article");

    card.className = "card photo-card";

    const image = document.createElement("img");

    image.className = "photo-image";

    image.alt = "Matched wedding photograph";

    image.loading = "lazy";

    image.style.objectFit = "contain";

    image.style.display = "none";


    const details = document.createElement("div");

    details.className = "photo-details";


    const filename = document.createElement("p");

    filename.className = "mb-2 fw-semibold";

    filename.textContent =
        match.original_filename || `Photo ${match.photo_id}`;


    const similarity = document.createElement("p");

    similarity.className = "similarity-score mb-2";

    similarity.textContent =
        `Similarity: ${formatSimilarity(match.similarity)}`;


    const fileSize = document.createElement("p");

    fileSize.className = "text-muted small mb-3";

    fileSize.textContent =
        `Size: ${formatFileSize(match.file_size)}`;


    const downloadButton = document.createElement("button");

    downloadButton.type = "button";

    downloadButton.className =
        "btn btn-primary download-button";

    downloadButton.textContent = "Download Photo";


    downloadButton.addEventListener(
        "click",
        () => downloadPhoto(
            match.photo_id,
            match.original_filename,
            downloadButton
        )
    );


    details.append(
        filename,
        similarity,
        fileSize,
        downloadButton
    );

    card.append(image, details);

    return {
        card,
        image
    };
}


/* =========================================
   10. DISPLAY MATCHED PHOTOS
   ========================================= */

async function displayMatches(matches) {

    photosContainer.replaceChildren();

    showElement(resultsSection);
    hideElement(emptyResults);

    const cards = [];

    // Create all photo cards first.
    for (const match of matches) {

        if (!match.photo_id) {
            continue;
        }

        const { card, image } =
            createPhotoCard(match);

        photosContainer.appendChild(card);

        cards.push({
            match,
            image
        });
    }

    if (cards.length === 0) {

        showElement(emptyResults);
        hideElement(resultsSection);

        return;
    }

    // Retrieve protected images.
    await Promise.all(
        cards.map(async ({ match, image }) => {

            try {

                const blob =
                    await fetchPhotoImage(match.photo_id);

                const objectURL =
                    createObjectURL(blob);

                image.src = objectURL;

                image.style.display = "block";

            } catch (error) {

                console.error(
                    `Unable to load photo ${match.photo_id}:`,
                    error
                );

                image.alt = "Unable to load this photograph";

                image.style.display = "block";

                image.style.height = "120px";

            }

        })
    );
}


/* =========================================
   11. LOAD MATCHING RESULTS
   ========================================= */

async function loadResults() {

    hideElement(errorContainer);
    hideElement(resultsSection);
    hideElement(emptyResults);

    showElement(loadingSection);

    photosContainer.replaceChildren();

    try {

        // Retrieve matching results.
        const response = await apiRequest(
            `/guest-sessions/${sessionId}/matches`,
            {
                method: "GET",
                auth: "guest"
            }
        );


        if (!response) {

            throw new Error(
                "Invalid response received from server."
            );
        }


        // Verify processing status.
        if (response.status !== "completed") {

            throw new Error(
                `Your photo matching is not complete. Current status: ${response.status}`
            );
        }


        const matches = Array.isArray(response.matches)
            ? response.matches
            : [];


        // Display total matches.
        resultsCount.textContent =
            response.total_matches ?? matches.length;


        hideElement(loadingSection);


        // Handle no matching photographs.
        if (matches.length === 0) {

            showElement(emptyResults);

            return;
        }


        // Display matching photographs.
        await displayMatches(matches);

    } catch (error) {

        console.error(
            "Results loading error:",
            error
        );

        showError(
            error.message || "Unable to load your wedding photographs."
        );
    }
}


/* =========================================
   12. RETRY BUTTON
   ========================================= */

retryButton.addEventListener(
    "click",
    loadResults
);


/* =========================================
   13. PAGE INITIALIZATION
   ========================================= */

if (initializePage()) {

    loadResults();
}
