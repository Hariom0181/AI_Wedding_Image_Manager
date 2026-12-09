
/*
 * AI Wedding - Guest Selfie Upload
 *
 * Responsibilities:
 * 1. Validate the selected selfie.
 * 2. Display an image preview.
 * 3. Upload the selfie to the backend.
 * 4. Monitor AI matching progress.
 * 5. Redirect to the results page.
 */

import {
    apiRequest,
    uploadFile,
    getAuthToken
} from "../../shared/js/api.js";

import {
    showAlert,
    setButtonLoading,
    showElement,
    hideElement
} from "../../shared/js/utils.js";


/* =========================================
   1. DOM ELEMENTS
   ========================================= */

const uploadForm =
    document.querySelector("#selfie-upload-form");

const selfieInput =
    document.querySelector("#selfie-file");

const uploadButton =
    document.querySelector("#upload-selfie-button");

const alertContainer =
    document.querySelector("#alert-container");

const previewContainer =
    document.querySelector("#preview-container");

const selfiePreview =
    document.querySelector("#selfie-preview");

const processingContainer =
    document.querySelector("#processing-container");

const processingMessage =
    document.querySelector("#processing-message");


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

const guestToken =
    getAuthToken("guest");

const sessionId =
    sessionIdFromURL || storedSessionId;


/* =========================================
   3. CONFIGURATION
   ========================================= */

const MAX_FILE_SIZE = 5 * 1024 * 1024;

const ALLOWED_TYPES = [
    "image/jpeg",
    "image/png",
    "image/webp"
];

const ALLOWED_EXTENSIONS = [
    ".jpg",
    ".jpeg",
    ".png",
    ".webp"
];

const POLLING_INTERVAL = 2000;

const MAX_POLL_ATTEMPTS = 120;

let selectedFile = null;
let previewURL = null;


/* =========================================
   4. INITIALIZE PAGE
   ========================================= */

function initializePage() {

    if (!sessionId || !guestToken) {

        showAlert(
            alertContainer,
            "Your guest session is missing or expired. Please scan the event QR code again.",
            "danger"
        );

        uploadForm.hidden = true;

        return;
    }

    if (
        storedSessionId &&
        sessionIdFromURL &&
        String(storedSessionId) !== String(sessionIdFromURL)
    ) {

        showAlert(
            alertContainer,
            "The session information does not match. Please start again using the event QR code.",
            "danger"
        );

        uploadForm.hidden = true;

        return;
    }

    if (!storedSessionId) {

        sessionStorage.setItem(
            "guest_session_id",
            String(sessionId)
        );
    }
}


/* =========================================
   5. VALIDATE SELFIE
   ========================================= */

function validateSelfie(file) {

    if (!file) {
        return "Please select a selfie.";
    }

    const fileName = file.name.toLowerCase();

    const hasValidExtension =
        ALLOWED_EXTENSIONS.some(
            extension => fileName.endsWith(extension)
        );

    if (!hasValidExtension) {
        return "Only JPG, JPEG, PNG and WEBP images are allowed.";
    }

    if (!ALLOWED_TYPES.includes(file.type)) {
        return "Invalid image format.";
    }

    if (file.size > MAX_FILE_SIZE) {
        return "Selfie size must not exceed 5 MB.";
    }

    if (file.size === 0) {
        return "The selected file is empty.";
    }

    return null;
}


/* =========================================
   6. IMAGE PREVIEW
   ========================================= */

function displayPreview(file) {

    if (previewURL) {
        URL.revokeObjectURL(previewURL);
    }

    previewURL = URL.createObjectURL(file);

    selfiePreview.src = previewURL;

    showElement(previewContainer);
}


/* =========================================
   7. HANDLE FILE SELECTION
   ========================================= */

selfieInput.addEventListener(
    "change",
    function () {

        const file = selfieInput.files[0];

        selectedFile = null;

        hideElement(previewContainer);

        if (previewURL) {
            URL.revokeObjectURL(previewURL);
            previewURL = null;
        }

        selfiePreview.removeAttribute("src");

        if (!file) {
            return;
        }

        const validationError =
            validateSelfie(file);

        if (validationError) {

            showAlert(
                alertContainer,
                validationError,
                "danger"
            );

            selfieInput.value = "";

            return;
        }

        selectedFile = file;

        showAlert(
            alertContainer,
            "Selfie selected successfully.",
            "success"
        );

        displayPreview(file);
    }
);


/* =========================================
   8. MONITOR MATCHING STATUS
   ========================================= */

async function monitorMatchingStatus() {

    let attempts = 0;

    showElement(processingContainer);

    hideElement(uploadForm);

    while (attempts < MAX_POLL_ATTEMPTS) {

        try {

            const response = await apiRequest(
                `/guest-sessions/${sessionId}/matches`,
                {
                    method: "GET",
                    auth: "guest"
                }
            );

            const status =
                response.status?.toLowerCase();

            if (status === "completed") {

                processingMessage.textContent =
                    "Your photos have been found! Redirecting...";

                window.location.href =
                    `/frontend/guest/results.html?session_id=${encodeURIComponent(sessionId)}`;

                return;
            }

            if (status === "expired") {

                throw new Error(
                    "Your guest session has expired. Please start again."
                );
            }
            if (status === "failed") {

                throw new Error(
                    response.failure_reason ||
                    "Photo matching failed. Please try again."
                );
            }
            if (status !== "processing") {

                throw new Error(
                    "Unexpected matching status received from server."
                );
            }

            processingMessage.textContent =
                "AI is comparing your selfie with wedding photos. Please wait...";

        } catch (error) {

            console.error(
                "Matching status error:",
                error
            );

            const message = error.status === 401
                ? "Your guest session has expired. Please scan the event QR code again to start a new session."
                : error.message || "Unable to check matching status.";

            showAlert(
                alertContainer,
                message,
                "danger"
            );

            showElement(uploadForm);
            hideElement(processingContainer);

            return;
        }

        attempts++;

        await new Promise(
            resolve => setTimeout(resolve, POLLING_INTERVAL)
        );
    }

    showAlert(
        alertContainer,
        "Photo matching is taking longer than expected. Please refresh the page later to check your results.",
        "warning"
    );

    showElement(uploadForm);
    hideElement(processingContainer);
}


/* =========================================
   9. UPLOAD SELFIE
   ========================================= */

async function handleSelfieUpload(event) {

    event.preventDefault();

    if (!selectedFile) {

        showAlert(
            alertContainer,
            "Please select a valid selfie first.",
            "danger"
        );

        return;
    }

    const validationError =
        validateSelfie(selectedFile);

    if (validationError) {

        showAlert(
            alertContainer,
            validationError,
            "danger"
        );

        return;
    }

    setButtonLoading(
        uploadButton,
        true,
        "Uploading..."
    );

    try {

        await uploadFile(
            `/guest-sessions/${sessionId}/selfie`,
            selectedFile,
            {
                auth: "guest",
                fieldName: "file"
            }
        );

        showAlert(
            alertContainer,
            "Selfie uploaded successfully. Starting AI matching...",
            "success"
        );

        await monitorMatchingStatus();

        } catch (error) {

            console.error(
                "Selfie upload error:",
                error
            );

            const message = error.status === 401
                ? "Your guest session has expired. Please scan the event QR code again to start a new session."
                : error.message || "Unable to upload your selfie.";

            showAlert(
                alertContainer,
                message,
                "danger"
            );

        } finally {

        setButtonLoading(
            uploadButton,
            false
        );
    }
}


/* =========================================
   10. FORM SUBMISSION
   ========================================= */

uploadForm.addEventListener(
    "submit",
    handleSelfieUpload
);


/* =========================================
   11. INITIALIZE
   ========================================= */

initializePage();
