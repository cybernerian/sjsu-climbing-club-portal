const HOME_URL = "/templates/index.html";

function isClerkLandingPage() {
    const path = window.location.pathname;
    return path === "/" || path === "/index.html";
}

function publishableKey() {
    const key = window.CLERK_PUBLISHABLE_KEY;
    if (typeof key !== "string") {
        return "";
    }
    const trimmed = key.trim();
    if (!/^pk_(test|live)_[A-Za-z0-9+/=_-]+$/.test(trimmed) || trimmed.includes("REPLACE")) {
        return "";
    }
    return trimmed;
}

function frontendApiHost(key) {
    const payload = key.split("_")[2];
    if (!payload) {
        return "";
    }
    try {
        return atob(payload).replace(/\$$/, "");
    } catch {
        return "";
    }
}

function loadScript(src, attributes) {
    return new Promise((resolve, reject) => {
        const script = document.createElement("script");
        script.src = src;
        script.crossOrigin = "anonymous";
        script.onload = () => resolve();
        script.onerror = () => reject(new Error(`Could not load ${src}`));
        if (attributes) {
            for (const [name, value] of Object.entries(attributes)) {
                script.setAttribute(name, value);
            }
        }
        document.head.appendChild(script);
    });
}

function showSetupMessage() {
    const setup = document.getElementById("auth-setup");
    if (setup) {
        setup.hidden = false;
    }
}

async function userIsOfficer() {
    try {
        const response = await fetch("/api/officer");
        if (!response.ok) {
            return false;
        }
        const body = await response.json();
        return body.isOfficer === true;
    } catch {
        return false;
    }
}

async function syncAccountLink() {
    const accountLink = document.getElementById("account-link");
    const userButton = document.getElementById("user-button");
    const manageLink = document.getElementById("manage-club");
    if (!accountLink || !userButton || !window.Clerk) {
        return;
    }

    if (window.Clerk.user) {
        accountLink.hidden = true;
        userButton.hidden = false;
        if (userButton.dataset.mounted !== "true") {
            window.Clerk.mountUserButton(userButton, {
                afterSignOutUrl: HOME_URL,
            });
            userButton.dataset.mounted = "true";
        }
        if (manageLink) {
            manageLink.hidden = !(await userIsOfficer());
        }
    } else {
        accountLink.hidden = false;
        userButton.hidden = true;
        if (manageLink) {
            manageLink.hidden = true;
        }
    }
}

async function startAuth() {
    const key = publishableKey();
    const host = key && frontendApiHost(key);
    if (!host) {
        if (isClerkLandingPage()) {
            window.location.replace(HOME_URL);
            return;
        }
        showSetupMessage();
        return;
    }

    const base = `https://${host}`;
    await loadScript(`${base}/npm/@clerk/ui@1/dist/ui.browser.js`);
    await loadScript(`${base}/npm/@clerk/clerk-js@6/dist/clerk.browser.js`, {
        "data-clerk-publishable-key": key,
    });

    if (!window.Clerk || !window.__internal_ClerkUICtor) {
        if (isClerkLandingPage()) {
            window.location.replace(HOME_URL);
            return;
        }
        showSetupMessage();
        return;
    }

    await window.Clerk.load({
        ui: { ClerkUI: window.__internal_ClerkUICtor },
    });

    if (isClerkLandingPage()) {
        window.location.replace(HOME_URL);
        return;
    }

    syncAccountLink();
    window.Clerk.addListener(syncAccountLink);

    const signInRoot = document.getElementById("sign-in");
    if (!signInRoot) {
        return;
    }

    if (window.Clerk.user) {
        window.location.replace(HOME_URL);
        return;
    }

    window.Clerk.mountSignIn(signInRoot, {
        routing: "hash",
        withSignUp: true,
        forceRedirectUrl: HOME_URL,
        fallbackRedirectUrl: HOME_URL,
        signUpForceRedirectUrl: HOME_URL,
        signUpFallbackRedirectUrl: HOME_URL,
        appearance: {
            variables: {
                colorPrimary: "#0b3d2c",
                colorTextOnPrimaryBackground: "#ffffff",
            },
        },
    });
}

document.addEventListener("DOMContentLoaded", () => {
    startAuth().catch((error) => {
        console.error(error);
        if (isClerkLandingPage()) {
            window.location.replace(HOME_URL);
            return;
        }
        showSetupMessage();
    });
});
