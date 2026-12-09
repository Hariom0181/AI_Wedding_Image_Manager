
/*
 * AI Wedding - Photographer Authentication
 *
 * Handles:
 * 1. Photographer registration
 * 2. Photographer login
 * 3. JWT token storage
 * 4. Photographer role verification
 */

import {
    apiRequest,
    setAuthToken,
    clearAuthToken
} from "../../shared/js/api.js";

import {
    showAlert,
    setButtonLoading
} from "../../shared/js/utils.js";


/* =========================================
   1. COMMON ELEMENTS
   ========================================= */

const alertContainer = document.querySelector(
    "#alert-container"
);

const registerForm = document.querySelector(
    "#register-form"
);

const loginForm = document.querySelector(
    "#login-form"
);


/* =========================================
   2. PHOTOGRAPHER REGISTRATION
   ========================================= */

if (registerForm) {

    registerForm.addEventListener("submit", async (event) => {

        event.preventDefault();

        const name = document.querySelector("#name").value.trim();

        const email = document.querySelector("#email").value.trim().toLowerCase();

        const password = document.querySelector("#password").value;

        const confirmPassword = document.querySelector(
            "#confirm-password"
        ).value;

        const registerButton = document.querySelector(
            "#register-button"
        );


        // Validate password confirmation.
        if (password !== confirmPassword) {

            showAlert(
                alertContainer,
                "Passwords do not match.",
                "danger"
            );

            return;
        }


        setButtonLoading(
            registerButton,
            true,
            "Creating account..."
        );


        try {

            const response = await apiRequest(
                "/users/register",
                {
                    method: "POST",
                    body: {
                        name,
                        email,
                        password
                    }
                }
            );


            showAlert(
                alertContainer,
                `Registration successful! Welcome, ${response.name}. Please login.`,
                "success"
            );

            registerForm.reset();

            // Redirect to login after successful registration.
            setTimeout(() => {

                window.location.href =
                    "/frontend/photographer/login.html";

            }, 1500);


        } catch (error) {

            console.error("Registration error:", error);

            showAlert(
                alertContainer,
                error.message || "Registration failed.",
                "danger"
            );

        } finally {

            setButtonLoading(
                registerButton,
                false
            );

        }

    });

}


/* =========================================
   3. PHOTOGRAPHER LOGIN
   ========================================= */

if (loginForm) {

    loginForm.addEventListener("submit", async (event) => {

        event.preventDefault();

        const email = document.querySelector("#email").value.trim().toLowerCase();

        const password = document.querySelector("#password").value;

        const loginButton = document.querySelector(
            "#login-button"
        );


        setButtonLoading(
            loginButton,
            true,
            "Logging in..."
        );


        try {

            // Step 1: Authenticate photographer.
            const tokenResponse = await apiRequest(
                "/users/login",
                {
                    method: "POST",
                    body: {
                        email,
                        password
                    }
                }
            );


            if (!tokenResponse.access_token) {

                throw new Error(
                    "Authentication token was not received."
                );

            }


            // Step 2: Verify authenticated user's identity and role.
            const user = await apiRequest(
                "/users/me",
                {
                    method: "GET",
                    token: tokenResponse.access_token
                }
            );


            // Step 3: Only photographers can access this interface.
            if (user.role !== "photographer") {

                throw new Error(
                    "Access denied. This account is not a photographer account."
                );

            }


            // Step 4: Store token only after role verification.
            setAuthToken(
                "photographer",
                tokenResponse.access_token
            );


            showAlert(
                alertContainer,
                "Login successful! Redirecting...",
                "success"
            );


            // Step 5: Open photographer dashboard.
            setTimeout(() => {

                window.location.href =
                    "/frontend/photographer/dashboard.html";

            }, 1000);


        } catch (error) {

            console.error("Login error:", error);

            showAlert(
                alertContainer,
                error.message || "Login failed.",
                "danger"
            );

        } finally {

            setButtonLoading(
                loginButton,
                false
            );

        }

    });

}
