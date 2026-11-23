const wallMap = document.getElementById("wall-map");
const markersRoot = document.getElementById("climb-markers");
const newClimbButton = document.getElementById("new-climb-button");
const placementHint = document.getElementById("placement-hint");
const climbStatus = document.getElementById("climb-status");
const climbDetails = document.getElementById("climb-details");
const climbDialog = document.getElementById("climb-dialog");
const climbForm = climbDialog.querySelector("form");
const climbFormError = document.getElementById("climb-form-error");
const pastClimbsSection = document.getElementById("past-climbs");
const pastClimbRows = document.getElementById("past-climb-rows");
const pastClimbsError = document.getElementById("past-climbs-error");

const LONG_DATE = { month: "long", day: "numeric", year: "numeric" };
const SHORT_DATE = { month: "2-digit", day: "2-digit", year: "2-digit" };

// The en-CA locale formats dates as YYYY-MM-DD in local time, the format the API uses.
const today = new Date().toLocaleDateString("en-CA");

let climbsOnWall = [];
let selectedClimbId = null;
// The climb open in the dialog, or null when the dialog is adding a new climb.
let climbBeingEdited = null;
// Where a new climb goes, as percentages of the wall map's width and height.
let newClimbPosition = null;
let isPlacingClimb = false;
let canEditClimbs = false;

async function requestJson(url, options) {
    const response = await fetch(url, options);
    if (!response.ok) {
        // Unhandled server errors come back as an HTML page, not JSON.
        const errorBody = await response.json().catch(() => ({}));
        throw new Error(errorBody.error ?? `Request failed with status ${response.status}.`);
    }
    return response.status === 204 ? null : response.json();
}

// Archiving sets end_date to today, so a climb leaves the wall the day it is archived.
function isOnWall(climb) {
    return climb.end_date === null || climb.end_date > today;
}

function formatDate(isoDate, dateStyle) {
    return isoDate ? new Date(`${isoDate}T00:00`).toLocaleDateString("en-US", dateStyle) : "";
}

function showClimb(climb) {
    selectedClimbId = climb.climb_id;
    document.getElementById("climb-name").textContent = climb.name;
    document.getElementById("climb-routesetter").textContent = climb.routesetter_names;
    const setOn = document.getElementById("climb-set-on");
    setOn.dateTime = climb.begin_date ?? "";
    setOn.textContent = formatDate(climb.begin_date, LONG_DATE);
    document.getElementById("climb-actual-grade").textContent = climb.grade;
    document.getElementById("climb-community-grade").textContent = climb.community_grade ?? "No ascents yet";
    document.getElementById("climb-ascents").textContent = String(climb.ascent_count);

    markersRoot.querySelectorAll(".climb-marker").forEach((marker) => {
        marker.setAttribute("aria-pressed", String(marker.dataset.climb_id === String(climb.climb_id)));
    });
}

function createMarker(climb) {
    const marker = document.createElement("button");
    marker.type = "button";
    marker.className = "climb-marker";
    marker.dataset.climb_id = climb.climb_id;
    marker.style.left = `${climb.x_position}%`;
    marker.style.top = `${climb.y_position}%`;
    if (climb.color) {
        marker.style.background = climb.color;
    }
    marker.setAttribute("aria-label", climb.name);
    marker.setAttribute("aria-pressed", "false");
    marker.addEventListener("click", () => showClimb(climb));
    return marker;
}

function renderClimbs() {
    markersRoot.replaceChildren(...climbsOnWall.map(createMarker));

    const hasClimbs = climbsOnWall.length > 0;
    climbDetails.hidden = !hasClimbs;
    climbStatus.hidden = hasClimbs;
    climbStatus.textContent = "No climbs on the wall yet.";
    if (hasClimbs) {
        const selectedClimb = climbsOnWall.find((climb) => climb.climb_id === selectedClimbId);
        showClimb(selectedClimb ?? climbsOnWall[0]);
    }
}

async function sendJson(url, method, body) {
    const headers = {
        "Content-Type": "application/json",
        ...(window.authHeaders ? await window.authHeaders() : {}),
    };
    return requestJson(url, {
        method,
        headers,
        body: JSON.stringify(body),
    });
}

function applyClimbPermissions() {
    document.getElementById("new-climb-button").hidden = !canEditClimbs;
    document.getElementById("edit-climb-button").hidden = !canEditClimbs;
    pastClimbRows.querySelectorAll("button").forEach((button) => {
        button.hidden = !canEditClimbs;
    });
}

async function unarchiveClimb(climb, unarchiveButton) {
    unarchiveButton.disabled = true;
    pastClimbsError.hidden = true;
    try {
        // The API reads only the climb fields it needs, so the whole climb can be sent back.
        await sendJson(`/api/climbs/${climb.climb_id}`, "PUT", { ...climb, end_date: null });
    } catch (error) {
        pastClimbsError.textContent = `Could not un-archive ${climb.name}: ${error.message}`;
        pastClimbsError.hidden = false;
        unarchiveButton.disabled = false;
        return;
    }
    selectedClimbId = climb.climb_id;
    await loadClimbs();
    wallMap.scrollIntoView({ behavior: "smooth", block: "center" });
}

function createPastClimbRow(climb) {
    const row = document.createElement("tr");
    const cellTexts = [
        climb.name,
        climb.grade,
        climb.community_grade ?? "—",
        climb.routesetter_names,
        formatDate(climb.begin_date, SHORT_DATE),
        formatDate(climb.end_date, SHORT_DATE),
        String(climb.ascent_count),
    ];
    for (const cellText of cellTexts) {
        row.insertCell().textContent = cellText;
    }

    const unarchiveButton = document.createElement("button");
    unarchiveButton.type = "button";
    unarchiveButton.className = "button";
    unarchiveButton.textContent = "Un-archive";
    unarchiveButton.addEventListener("click", () => unarchiveClimb(climb, unarchiveButton));
    row.insertCell().append(unarchiveButton);
    return row;
}

// Most recently taken down first.
function renderPastClimbs(pastClimbs) {
    pastClimbs.sort((first, second) => second.end_date.localeCompare(first.end_date));
    pastClimbRows.replaceChildren(...pastClimbs.map(createPastClimbRow));
    pastClimbsSection.hidden = pastClimbs.length === 0;
    applyClimbPermissions();
}

async function loadClimbs() {
    try {
        const allClimbs = await requestJson("/api/climbs");
        climbsOnWall = allClimbs.filter(isOnWall);
        renderClimbs();
        renderPastClimbs(allClimbs.filter((climb) => !isOnWall(climb)));
    } catch (error) {
        climbDetails.hidden = true;
        climbStatus.hidden = false;
        climbStatus.textContent = `Could not load climbs: ${error.message}`;
    }
}

async function loadRoutesetterOptions() {
    const routesetters = await requestJson("/api/routesetters");
    const options = routesetters.map((routesetter) => {
        const checkbox = document.createElement("input");
        checkbox.type = "checkbox";
        checkbox.name = "routesetter_ids";
        checkbox.value = routesetter.routesetter_id;

        const option = document.createElement("label");
        option.className = "routesetter-option";
        option.append(checkbox, routesetter.name);
        return option;
    });
    document.getElementById("climb-routesetters").append(...options);
}

function routesetterCheckboxes() {
    return climbForm.querySelectorAll("[name=routesetter_ids]");
}

function openClimbDialog(climb) {
    climbBeingEdited = climb;
    climbForm.reset();
    climbFormError.hidden = true;
    climbDialog.querySelector("h2").textContent = climb ? "Edit Climb" : "New Climb";
    climbForm.querySelectorAll("[data-edit_only]").forEach((button) => {
        button.hidden = !climb;
    });

    if (climb) {
        climbForm.elements.name.value = climb.name;
        climbForm.elements.grade.value = climb.grade;
        climbForm.elements.begin_date.value = climb.begin_date;
        if (climb.color) {
            climbForm.elements.color.value = climb.color;
        }
        routesetterCheckboxes().forEach((checkbox) => {
            checkbox.checked = climb.routesetter_ids.includes(Number(checkbox.value));
        });
    } else {
        climbForm.elements.begin_date.value = today;
    }

    climbDialog.showModal();
}

// Returns the ID of the saved climb, so it stays selected after reloading.
async function saveClimb(endDate) {
    const position = climbBeingEdited ?? newClimbPosition;
    const climbFields = {
        name: climbForm.elements.name.value,
        grade: climbForm.elements.grade.value,
        begin_date: climbForm.elements.begin_date.value,
        end_date: endDate,
        x_position: position.x_position,
        y_position: position.y_position,
        color: climbForm.elements.color.value,
        routesetter_ids: [...routesetterCheckboxes()]
            .filter((checkbox) => checkbox.checked)
            .map((checkbox) => Number(checkbox.value)),
    };
    if (climbBeingEdited) {
        await sendJson(`/api/climbs/${climbBeingEdited.climb_id}`, "PUT", climbFields);
        return climbBeingEdited.climb_id;
    }
    const createdClimb = await sendJson("/api/climbs", "POST", climbFields);
    return createdClimb.climb_id;
}

async function runClimbAction(action) {
    if (action === "delete") {
        const headers = window.authHeaders ? await window.authHeaders() : {};
        await requestJson(`/api/climbs/${climbBeingEdited.climb_id}`, { method: "DELETE", headers });
        return null;
    }
    if (action === "archive") {
        await saveClimb(today);
        return null;
    }
    return saveClimb(climbBeingEdited?.end_date ?? null);
}

function setPlacingClimb(isPlacing) {
    isPlacingClimb = isPlacing;
    wallMap.classList.toggle("placing", isPlacing);
    placementHint.hidden = !isPlacing;
    newClimbButton.textContent = isPlacing ? "Cancel" : "New Climb";
}

function placeNewClimb(clickEvent) {
    if (!isPlacingClimb || clickEvent.target.closest(".climb-marker")) {
        return;
    }
    const bounds = wallMap.getBoundingClientRect();
    // Climbs store positions as DECIMAL(5, 2) percentages.
    newClimbPosition = {
        x_position: Number(((clickEvent.clientX - bounds.left) / bounds.width * 100).toFixed(2)),
        y_position: Number(((clickEvent.clientY - bounds.top) / bounds.height * 100).toFixed(2)),
    };
    setPlacingClimb(false);
    openClimbDialog(null);
}

climbForm.addEventListener("submit", async (submitEvent) => {
    submitEvent.preventDefault();
    const action = submitEvent.submitter.value;
    if (action === "delete" && !confirm(`Delete ${climbBeingEdited.name}? Its logged ascents are deleted too.`)) {
        return;
    }

    try {
        selectedClimbId = await runClimbAction(action);
    } catch (error) {
        climbFormError.textContent = error.message;
        climbFormError.hidden = false;
        return;
    }
    climbDialog.close();
    // Renaming or deleting a climb changes the ascents table too (loadAscents is in ascents.js).
    await Promise.all([loadClimbs(), loadAscents()]);
});

newClimbButton.addEventListener("click", () => setPlacingClimb(!isPlacingClimb));
wallMap.addEventListener("click", placeNewClimb);
document.getElementById("edit-climb-button").addEventListener("click", () => {
    openClimbDialog(climbsOnWall.find((climb) => climb.climb_id === selectedClimbId));
});

document.addEventListener("auth-ready", () => {
    canEditClimbs = window.currentAccount?.isRoutesetter === true;
    applyClimbPermissions();
});

loadClimbs();
loadRoutesetterOptions().catch((error) => {
    document.getElementById("climb-routesetters").append(`Could not load routesetters: ${error.message}`);
});
