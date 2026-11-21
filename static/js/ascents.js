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

function showClimbOptions(climbs) {
    const climbOptions = climbs.map((climb) => new Option(`${climb.name} (${climb.grade})`, climb.climb_id));
    if (climbOptions.length === 0) {
        climbOptions.push(new Option("No climbs on the wall yet", ""));
    }
    ascentForm.elements.climb_id.replaceChildren(...climbOptions);
}

// Start the climber's grade at the climb's set grade, which most people agree with.
function suggestClimbGrade() {
    const chosenClimb = climbsOnWall.find((climb) => climb.climb_id === Number(ascentForm.elements.climb_id.value));
    if (chosenClimb) {
        ascentForm.elements.ascent_grade.value = chosenClimb.grade;
    }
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
    ascentForm.elements.climb_id.disabled = Boolean(ascent);

    if (ascent) {
        // The climb may be archived, so it isn't necessarily on the wall.
        showClimbOptions([{ climb_id: ascent.climb_id, name: ascent.climb_name, grade: ascent.climb_grade }]);
        ascentForm.elements.member_id.value = ascent.member_id;
        ascentForm.elements.ascent_grade.value = ascent.ascent_grade;
        ascentForm.elements.ascent_date.value = ascent.ascent_date;
    } else {
        showClimbOptions(climbsOnWall);
        if (selectedClimbId !== null) {
            ascentForm.elements.climb_id.value = selectedClimbId;
        }
        suggestClimbGrade();
        ascentForm.elements.ascent_date.value = today;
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

ascentForm.elements.climb_id.addEventListener("change", suggestClimbGrade);
document.getElementById("log-ascent-button").addEventListener("click", () => openAscentDialog(null));

loadAscents();
loadClimberOptions().catch((error) => {
    ascentForm.elements.member_id.append(new Option(`Could not load climbers: ${error.message}`, ""));
});
