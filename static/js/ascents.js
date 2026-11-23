// Uses requestJson, sendJson, formatDate, today, climbsOnWall, selectedClimbId
// and loadClimbs from wall-map.js, which loads first.
const ascentRows = document.getElementById("ascent-rows");
const ascentsTable = document.getElementById("ascents-table");
const ascentsStatus = document.getElementById("ascents-status");
const ascentDialog = document.getElementById("ascent-dialog");
const ascentForm = ascentDialog.querySelector("form");
const ascentFormError = document.getElementById("ascent-form-error");

// The ascent open in the dialog, or null when logging a new one.
let ascentBeingEdited = null;

function createAscentRow(ascent) {
    const row = document.createElement("tr");
    const cellTexts = [
        `${ascent.first_name} ${ascent.last_name}`,
        ascent.climb_name,
        ascent.ascent_grade,
        formatDate(ascent.ascent_date, SHORT_DATE),
    ];
    for (const cellText of cellTexts) {
        row.insertCell().textContent = cellText;
    }

    const editButton = document.createElement("button");
    editButton.type = "button";
    editButton.className = "button";
    editButton.textContent = "Edit";
    editButton.addEventListener("click", () => openAscentDialog(ascent));
    row.insertCell().append(editButton);
    return row;
}

async function loadAscents() {
    try {
        const ascents = await requestJson("/api/ascents");
        ascentRows.replaceChildren(...ascents.map(createAscentRow));
        ascentsTable.hidden = ascents.length === 0;
        ascentsStatus.hidden = ascents.length > 0;
        ascentsStatus.textContent = "No ascents logged yet.";
    } catch (error) {
        ascentsTable.hidden = true;
        ascentsStatus.hidden = false;
        ascentsStatus.textContent = `Could not load ascents: ${error.message}`;
    }
}

async function loadClimberOptions() {
    const members = await requestJson("/api/members");
    ascentForm.elements.member_id.append(...members.map((member) => new Option(member.name, member.member_id)));
}

const ascentMarkers = document.getElementById("ascent-markers");
const ascentClimbName = document.getElementById("ascent-climb-name");

function renderAscentMap(selectedClimbIdOnMap) {
    ascentMarkers.replaceChildren(...climbsOnWall.map((climb) => {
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
        marker.setAttribute("aria-pressed", String(climb.climb_id === selectedClimbIdOnMap));
        marker.addEventListener("click", () => {
            // An existing ascent keeps its climb; a new one is chosen from the map.
            if (!ascentBeingEdited) {
                selectAscentClimb(climb);
            }
        });
        return marker;
    }));
}

function selectAscentClimb(climb) {
    ascentForm.elements.climb_id.value = climb.climb_id;
    ascentClimbName.textContent = climb.name;
    ascentForm.elements.ascent_grade.value = climb.grade;
    ascentMarkers.querySelectorAll(".climb-marker").forEach((marker) => {
        marker.setAttribute("aria-pressed", String(marker.dataset.climb_id === String(climb.climb_id)));
    });
}

function openAscentDialog(ascent) {
    ascentBeingEdited = ascent;
    ascentForm.reset();
    ascentFormError.hidden = true;
    ascentDialog.querySelector("h2").textContent = ascent ? "Edit Ascent" : "Log Ascent";
    ascentForm.querySelectorAll("[data-edit_only]").forEach((button) => {
        button.hidden = !ascent;
    });
    // The climber and climb identify a logged ascent, so only its grade and date can change.
    ascentForm.elements.member_id.disabled = Boolean(ascent);

    if (ascent) {
        ascentForm.elements.climb_id.value = ascent.climb_id;
        ascentClimbName.textContent = ascent.climb_name;
        ascentForm.elements.member_id.value = ascent.member_id;
        ascentForm.elements.ascent_grade.value = ascent.ascent_grade;
        ascentForm.elements.ascent_date.value = ascent.ascent_date;
        renderAscentMap(ascent.climb_id);
    } else {
        ascentForm.elements.climb_id.value = "";
        ascentClimbName.textContent = climbsOnWall.length ? "Click a climb on the map" : "No climbs on the wall yet";
        ascentForm.elements.ascent_date.value = today;
        renderAscentMap(null);
        const selectedClimb = climbsOnWall.find((climb) => climb.climb_id === selectedClimbId);
        if (selectedClimb) {
            selectAscentClimb(selectedClimb);
        }
        // A signed-in member logs the ascent as themselves.
        if (window.currentAccount?.memberId) {
            ascentForm.elements.member_id.value = window.currentAccount.memberId;
            ascentForm.elements.member_id.disabled = true;
        }
    }

    ascentDialog.showModal();
}

async function runAscentAction(action) {
    const editableFields = {
        ascent_date: ascentForm.elements.ascent_date.value,
        ascent_grade: ascentForm.elements.ascent_grade.value,
    };
    if (!ascentBeingEdited) {
        return sendJson("/api/ascents", "POST", {
            ...editableFields,
            member_id: Number(ascentForm.elements.member_id.value),
            climb_id: Number(ascentForm.elements.climb_id.value),
        });
    }

    const ascentUrl = `/api/ascents/${ascentBeingEdited.member_id}/${ascentBeingEdited.climb_id}`;
    if (action === "delete") {
        return requestJson(ascentUrl, { method: "DELETE" });
    }
    return sendJson(ascentUrl, "PUT", editableFields);
}

ascentForm.addEventListener("submit", async (submitEvent) => {
    submitEvent.preventDefault();
    if (!ascentForm.elements.climb_id.value) {
        ascentFormError.textContent = "Click a climb on the map.";
        ascentFormError.hidden = false;
        return;
    }
    const action = submitEvent.submitter.value;
    if (action === "delete" && !confirm(`Delete this ascent of ${ascentBeingEdited.climb_name}?`)) {
        return;
    }

    try {
        await runAscentAction(action);
    } catch (error) {
        ascentFormError.textContent = error.message;
        ascentFormError.hidden = false;
        return;
    }
    ascentDialog.close();
    // Ascents change each climb's ascent count and community grade.
    await Promise.all([loadAscents(), loadClimbs()]);
});

document.getElementById("log-ascent-button").addEventListener("click", () => openAscentDialog(null));

loadAscents();
loadClimberOptions().catch((error) => {
    ascentForm.elements.member_id.append(new Option(`Could not load climbers: ${error.message}`, ""));
});
