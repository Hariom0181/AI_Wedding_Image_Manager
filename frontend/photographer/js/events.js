
/*
 * AI Wedding - Photographer Event Management
 */

import {
    apiRequest,
    uploadFile,
    clearAuthToken
} from "../../shared/js/api.js";

import {
    showAlert,
    hideElement,
    showElement,
    formatDate,
    formatFileSize,
    setButtonLoading
} from "../../shared/js/utils.js";


/* =========================================
   1. DOM ELEMENTS
   ========================================= */

const alertContainer = document.querySelector("#alert-container");

const photosContainer = document.querySelector("#photos-container");
const photosLoading = document.querySelector("#photos-loading");
const emptyPhotos = document.querySelector("#empty-photos");

const uploadForm = document.querySelector("#photo-upload-form");
const photoFilesInput = document.querySelector("#photo-files");
const uploadButton = document.querySelector("#upload-button");

const uploadProgress = document.querySelector("#upload-progress");
const uploadProgressText = document.querySelector("#upload-progress-text");

const qrContainer = document.querySelector("#qr-code");
const downloadQRButton = document.querySelector("#download-qr-button");


/* =========================================
   2. EVENT IDENTIFICATION
   ========================================= */

const urlParams = new URLSearchParams(window.location.search);

const eventId = urlParams.get("id");

let currentEvent = null;


/* =========================================
   3. AUTHENTICATION
   ========================================= */

async function verifyPhotographer() {

    try {

        const user = await apiRequest("/users/me", {
            auth: "photographer"
        });

        if (user.role !== "photographer") {
            throw new Error("Photographer access required.");
        }

        return true;

    } catch (error) {

        clearAuthToken("photographer");

        window.location.href =
            "/frontend/photographer/login.html";

        return false;
    }
}


/* =========================================
   4. LOAD EVENT DETAILS
   ========================================= */

async function loadEventDetails() {

    if (!eventId || !/^\d+$/.test(eventId)) {

        showAlert(
            alertContainer,
            "Invalid event ID.",
            "danger"
        );

        return false;
    }

    try {

        currentEvent = await apiRequest(
            `/events/${eventId}`,
            {
                auth: "photographer"
            }
        );

        document.querySelector("#event-name").textContent =
            currentEvent.event_name;

        document.querySelector("#event-date").textContent =
            currentEvent.event_date
                ? formatDate(currentEvent.event_date, {
                    dateStyle: "long",
                    timeStyle: "short"
                })
                : "Event date not specified";

        document.querySelector("#event-id").textContent =
            currentEvent.id;

        document.querySelector("#public-code").textContent =
            currentEvent.public_code;

        updateGalleryStatus(currentEvent.gallery_status);

        generateQRCode(currentEvent.public_code);

        return true;

    } catch (error) {

        console.error("Event loading error:", error);

        showAlert(
            alertContainer,
            error.message || "Unable to load event details.",
            "danger"
        );

        return false;
    }
}


/* =========================================
   5. GALLERY STATUS
   ========================================= */

function updateGalleryStatus(statusValue) {

    const statusElement =
        document.querySelector("#gallery-status");

    const statusClasses = {
        ready: "status-ready",
        processing: "status-processing",
        upload_pending: "status-pending",
        created: "status-pending",
        failed: "status-failed"
    };

    statusElement.className =
        `status-badge ${statusClasses[statusValue] || "status-pending"}`;

    statusElement.textContent =
        String(statusValue || "unknown")
            .replaceAll("_", " ")
            .toUpperCase();
}


/* =========================================
   6. GENERATE GUEST QR CODE
   ========================================= */

function generateQRCode(publicCode) {

    if (!publicCode || typeof QRCode === "undefined") {

        showAlert(
            alertContainer,
            "Unable to generate the guest QR code.",
            "danger"
        );

        return;
    }

    // Construct guest access URL.
    const guestURL = new URL(
        "/frontend/guest/index.html",
        window.location.origin
    );

    guestURL.searchParams.set("code", publicCode);

    // Clear previous QR code.
    qrContainer.replaceChildren();

    // Generate QR code.
    new QRCode(qrContainer, {
        text: guestURL.toString(),
        width: 220,
        height: 220,
        colorDark: "#000000",
        colorLight: "#ffffff",
        correctLevel: QRCode.CorrectLevel.H
    });

    document.querySelector("#guest-access-url").textContent =
        guestURL.toString();

    downloadQRButton.disabled = false;
}


/* =========================================
   7. DOWNLOAD QR CODE
   ========================================= */

downloadQRButton.addEventListener("click", () => {

    const qrImage = qrContainer.querySelector("img");

    const qrCanvas = qrContainer.querySelector("canvas");

    const imageURL = qrImage?.src ||
        qrCanvas?.toDataURL("image/png");

    if (!imageURL) {

        showAlert(
            alertContainer,
            "QR code is not ready for download.",
            "warning"
        );

        return;
    }

    const downloadLink = document.createElement("a");

    downloadLink.href = imageURL;

    downloadLink.download =
        `AI-Wedding-Event-${eventId}-QR.png`;

    downloadLink.click();
});


/* =========================================
   8. LOAD UPLOADED PHOTOS
   ========================================= */

async function loadPhotos() {

    showElement(photosLoading);

    hideElement(emptyPhotos);

    photosContainer.replaceChildren();

    try {

        const photos = await apiRequest(
            `/photos/event/${eventId}`,
            {
                auth: "photographer"
            }
        );

        displayPhotos(photos);

    } catch (error) {

        console.error("Photo loading error:", error);

        showAlert(
            alertContainer,
            error.message || "Unable to load photos.",
            "danger"
        );

    } finally {

        hideElement(photosLoading);
    }
}


/* =========================================
   9. DISPLAY PHOTO CARDS
   ========================================= */

function displayPhotos(photos) {

    photosContainer.replaceChildren();

    if (!photos || photos.length === 0) {

        showElement(emptyPhotos);

        return;
    }

    hideElement(emptyPhotos);

    photos.forEach(photo => {

        const column = document.createElement("div");

        column.className = "col-12 col-md-6 col-lg-4";


        const card = document.createElement("div");

        card.className = "card h-100";


        const title = document.createElement("h3");

        title.className = "card-title";

        title.textContent = photo.original_filename;


        const size = document.createElement("p");

        size.className = "text-muted";

        size.textContent = photo.file_size != null
            ? formatFileSize(photo.file_size)
            : "File size unavailable";


        const status = document.createElement("span");

        const statusClasses = {
            completed: "status-ready",
            processing: "status-processing",
            pending: "status-pending",
            failed: "status-failed"
        };

        status.className =
            `status-badge ${statusClasses[photo.processing_status] || "status-pending"}`;

        status.textContent =
            String(photo.processing_status || "unknown")
                .toUpperCase();


        const uploadedDate = document.createElement("p");

        uploadedDate.className = "text-muted mt-2";

        uploadedDate.textContent = photo.uploaded_at
            ? `Uploaded: ${formatDate(photo.uploaded_at)}`
            : "Upload date unavailable";


        const deleteButton = document.createElement("button");

        deleteButton.type = "button";

        deleteButton.className = "btn btn-danger mt-2";

        deleteButton.textContent = "Delete Photo";

        deleteButton.addEventListener("click", () => {
            deletePhoto(photo.id, deleteButton);
        });


        card.append(
            title,
            size,
            status,
            uploadedDate,
            deleteButton
        );

        column.appendChild(card);

        photosContainer.appendChild(column);
    });
}


/* =========================================
   10. UPLOAD MULTIPLE PHOTOS
   ========================================= */

uploadForm.addEventListener("submit", async (event) => {

    event.preventDefault();

    const files = Array.from(photoFilesInput.files);

    if (files.length === 0) {

        showAlert(
            alertContainer,
            "Please select at least one photo.",
            "warning"
        );

        return;
    }

    const allowedTypes = [
        "image/jpeg",
        "image/png",
        "image/webp"
    ];

    const invalidFile = files.find(file => {

        const extension = file.name
            .split(".")
            .pop()
            .toLowerCase();

        return !allowedTypes.includes(file.type) ||
            !["jpg", "jpeg", "png", "webp"].includes(extension);
    });

    if (invalidFile) {

        showAlert(
            alertContainer,
            `Unsupported image file: ${invalidFile.name}`,
            "danger"
        );

        return;
    }

    setButtonLoading(
        uploadButton,
        true,
        "Uploading..."
    );

    showElement(uploadProgress);

    let successfulUploads = 0;

    let failedUploads = 0;

    try {

        // Upload each photo using the existing single-file endpoint.
        for (let index = 0; index < files.length; index++) {

            const file = files[index];

            uploadProgressText.textContent =
                `Uploading ${index + 1} of ${files.length}: ${file.name}`;

            try {

                await uploadFile(
                    `/photos/event/${eventId}/upload`,
                    file,
                    {
                        auth: "photographer"
                    }
                );

                successfulUploads++;

            } catch (error) {

                console.error(
                    `Upload failed for ${file.name}:`,
                    error
                );

                failedUploads++;
            }
        }

        // Display final upload summary.
        showAlert(
            alertContainer,
            `Upload complete. Successful: ${successfulUploads}. Failed: ${failedUploads}.`,
            failedUploads === 0 ? "success" : "warning"
        );

        uploadForm.reset();

        // Refresh event and photo information.
        await loadEventDetails();

        await loadPhotos();

    } finally {

        setButtonLoading(
            uploadButton,
            false
        );

        uploadProgressText.textContent = "Upload process finished.";
    }
});


/* =========================================
   11. DELETE PHOTO
   ========================================= */

async function deletePhoto(photoId, button) {

    const confirmed = window.confirm(
        "Are you sure you want to delete this photo?"
    );

    if (!confirmed) {
        return;
    }

    setButtonLoading(
        button,
        true,
        "Deleting..."
    );

    try {

        await apiRequest(
            `/photos/${photoId}`,
            {
                method: "DELETE",
                auth: "photographer"
            }
        );

        showAlert(
            alertContainer,
            "Photo deleted successfully.",
            "success"
        );

        await loadEventDetails();

        await loadPhotos();

    } catch (error) {

        showAlert(
            alertContainer,
            error.message || "Unable to delete photo.",
            "danger"
        );

        setButtonLoading(
            button,
            false
        );
    }
}


/* =========================================
   12. REFRESH PHOTOS
   ========================================= */

document.querySelector(
    "#refresh-photos-button"
).addEventListener("click", async () => {

    await loadEventDetails();

    await loadPhotos();
});


/* =========================================
   13. LOGOUT
   ========================================= */

document.querySelector(
    "#logout-button"
).addEventListener("click", () => {

    clearAuthToken("photographer");

    window.location.href =
        "/frontend/photographer/login.html";
});


/* =========================================
   14. INITIALIZE PAGE
   ========================================= */

async function initializeEventPage() {

    const authenticated = await verifyPhotographer();

    if (!authenticated) {
        return;
    }

    const eventLoaded = await loadEventDetails();

    if (!eventLoaded) {
        return;
    }

    await loadPhotos();
}

initializeEventPage();
