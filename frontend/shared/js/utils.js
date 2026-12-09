
/*
 * AI Wedding - Shared Utility Module
 * Reusable functions for frontend interfaces.
 */


/* 1. Display an alert message */

export function showAlert(
    container,
    message,
    type = "info"
) {
    if (typeof container === "string") {
        container = document.querySelector(container);
    }

    if (!container) {
        console.error("Alert container not found.");
        return;
    }

    const allowedTypes = [
        "success",
        "danger",
        "warning",
        "info"
    ];

    if (!allowedTypes.includes(type)) {
        type = "info";
    }

    const alert = document.createElement("div");

    alert.className = `alert alert-${type}`;
    alert.setAttribute("role", "alert");

    // Use textContent to avoid HTML injection.
    alert.textContent = message;

    container.replaceChildren(alert);
}


/* 2. Hide an HTML element */

export function hideElement(element) {
    if (typeof element === "string") {
        element = document.querySelector(element);
    }

    if (element) {
        element.classList.add("hidden");
    }
}


/* 3. Show an HTML element */

export function showElement(element) {
    if (typeof element === "string") {
        element = document.querySelector(element);
    }

    if (element) {
        element.classList.remove("hidden");
    }
}


/* 4. Format a date */


export function formatDate(
    dateValue,
    options = {}
) {
    if (!dateValue) {
        return "Not available";
    }

    const date = new Date(dateValue);

    if (Number.isNaN(date.getTime())) {
        return "Invalid date";
    }

    // Use default date components only when
    // dateStyle and timeStyle are not provided.
    const hasStyleOptions =
        "dateStyle" in options || "timeStyle" in options;

    const defaultOptions = hasStyleOptions
        ? {}
        : {
            day: "2-digit",
            month: "short",
            year: "numeric"
        };

    return new Intl.DateTimeFormat(
        "en-IN",
        {
            ...defaultOptions,
            ...options
        }
    ).format(date);
}


/* 5. Format file size */

export function formatFileSize(bytes) {
    if (
        typeof bytes !== "number" ||
        !Number.isFinite(bytes) ||
        bytes < 0
    ) {
        return "Invalid file size";
    }

    if (bytes === 0) {
        return "0 Bytes";
    }

    const units = [
        "Bytes",
        "KB",
        "MB",
        "GB",
        "TB"
    ];

    const index = Math.min(
        Math.floor(Math.log(bytes) / Math.log(1024)),
        units.length - 1
    );

    const size = bytes / Math.pow(1024, index);

    return `${size.toFixed(2)} ${units[index]}`;
}


/* 6. Set button loading state */

export function setButtonLoading(
    button,
    isLoading,
    loadingText = "Please wait..."
) {
    if (typeof button === "string") {
        button = document.querySelector(button);
    }

    if (!button) {
        return;
    }

    if (isLoading) {
        // Preserve original button content.
        if (!button.dataset.originalContent) {
            button.dataset.originalContent = button.innerHTML;
        }

        button.disabled = true;
        button.textContent = loadingText;

    } else {
        button.disabled = false;

        if (button.dataset.originalContent) {
            button.innerHTML = button.dataset.originalContent;
            delete button.dataset.originalContent;
        }
    }
}


/* 7. Escape HTML special characters */

export function escapeHTML(value) {
    const element = document.createElement("div");

    element.textContent = String(value ?? "");

    return element.innerHTML;
}
