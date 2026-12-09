
/*
 * AI Wedding - Shared API Module
 * Handles communication between frontend and FastAPI backend.
 */

// Empty base URL means requests use the current origin.
const API_BASE_URL = "";

// Separate authentication storage keys.
export const TOKEN_KEYS = {
    photographer: "photographer_access_token",
    guest: "guest_access_token"
};


// Custom API error class.
export class ApiError extends Error {
    constructor(message, status, details = null) {
        super(message);
        this.name = "ApiError";
        this.status = status;
        this.details = details;
    }
}


// Store an authentication token.
export function setAuthToken(type, token) {
    const key = TOKEN_KEYS[type];

    if (!key) {
        throw new Error("Invalid authentication type.");
    }

    sessionStorage.setItem(key, token);
}


// Retrieve an authentication token.
export function getAuthToken(type) {
    const key = TOKEN_KEYS[type];

    if (!key) {
        throw new Error("Invalid authentication type.");
    }

    return sessionStorage.getItem(key);
}


// Remove an authentication token.
export function clearAuthToken(type) {
    const key = TOKEN_KEYS[type];

    if (!key) {
        throw new Error("Invalid authentication type.");
    }

    sessionStorage.removeItem(key);
}


// Clear both authentication tokens.
export function clearAllAuthTokens() {
    Object.values(TOKEN_KEYS).forEach(key => {
        sessionStorage.removeItem(key);
    });
}


// Main API request function.
export async function apiRequest(
    path,
    {
        method = "GET",
        body = undefined,
        auth = null,
        token = null,
        headers = {},
        responseType = "json"
    } = {}
) {
    const requestHeaders = new Headers(headers);

    // Add authentication when required.
    const accessToken = token || (auth ? getAuthToken(auth) : null);

    if (accessToken) {
        requestHeaders.set(
            "Authorization",
            `Bearer ${accessToken}`
        );
    }

    // Prepare request body.
    let requestBody = body;

    if (
        body !== undefined &&
        !(body instanceof FormData)
    ) {
        requestHeaders.set("Content-Type", "application/json");
        requestBody = JSON.stringify(body);
    }

    try {
        const response = await fetch(
            `${API_BASE_URL}${path}`,
            {
                method,
                headers: requestHeaders,
                body: requestBody
            }
        );

        if (!response.ok) {
            let errorDetails = null;

            try {
                errorDetails = await response.json();
            } catch {
                errorDetails = null;
            }

            const message =
                typeof errorDetails?.detail === "string"
                    ? errorDetails.detail
                    : `Request failed with status ${response.status}`;

            throw new ApiError(
                message,
                response.status,
                errorDetails
            );
        }

        if (response.status === 204) {
            return null;
        }

        if (responseType === "blob") {
            return await response.blob();
        }

        if (responseType === "text") {
            return await response.text();
        }

        return await response.json();

    } catch (error) {
        if (error instanceof ApiError) {
            throw error;
        }

        throw new Error(
            `Unable to communicate with the server: ${error.message}`
        );
    }
}


// Upload a file using multipart/form-data.
export async function uploadFile(
    path,
    file,
    {
        auth = null,
        token = null,
        fieldName = "file"
    } = {}
) {
    const formData = new FormData();

    formData.append(fieldName, file);

    return apiRequest(path, {
        method: "POST",
        body: formData,
        auth,
        token
    });
}
