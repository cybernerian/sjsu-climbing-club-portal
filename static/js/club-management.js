// Each table row stores its values as data-* attributes named after the form
// fields, so an Edit button fills the dialog from its row. Buttons outside a
// row open the same dialog empty, for adding.
const SHORT_DATE = { month: "2-digit", day: "2-digit", year: "2-digit" };
const EVENT_DATE = { month: "long", day: "numeric", year: "numeric", hour: "numeric", minute: "2-digit" };

const clubStatus = document.getElementById("club-status");
const memberSearch = document.getElementById("member-search");

const RESOURCES = {
    "member-dialog": {
        path: "/api/club/members",
        idField: "member_id",
        fields: ["sjsu_id", "discord_name", "school_year", "first_name", "last_name", "email", "join_date"],
        label: "member",
    },
    "event-dialog": {
        path: "/api/club/events",
        idField: "event_id",
        fields: ["event_name", "event_date", "location", "description", "price"],
        label: "event",
    },
    "officer-dialog": {
        path: "/api/club/officers",
        idField: "officer_id",
        fields: ["member_id", "position"],
        label: "officer",
    },
    "routesetter-dialog": {
        path: "/api/club/routesetters",
        idField: "routesetter_id",
        fields: ["member_id", "routesetting_name"],
        label: "routesetter",
    },
};

function formatDate(isoDate) {
    return isoDate ? new Date(`${isoDate}T00:00`).toLocaleDateString("en-US", SHORT_DATE) : "";
}

function formatEventDate(isoDate) {
    return isoDate ? new Date(isoDate).toLocaleString("en-US", EVENT_DATE) : "";
}

function formatPrice(price) {
    return Number(price) === 0 ? "Free" : `$${Number(price).toFixed(2)}`;
}

function prepareDialog(openButton) {
    const dialog = document.getElementById(openButton.getAttribute("commandfor"));
    const form = dialog.querySelector("form");
    const row = openButton.closest("tr");
    const formError = form.querySelector(".form-error");

    form.reset();
    formError.hidden = true;
    if (row) {
        for (const [fieldName, fieldValue] of Object.entries(row.dataset)) {
            if (form.elements[fieldName] && form.elements[fieldName].type !== "file") {
                form.elements[fieldName].value = fieldValue;
            }
        }
    }

    const preview = form.querySelector(".current-image");
    if (preview) {
        const imageUrl = row?.dataset.image_url || "";
        preview.hidden = imageUrl === "";
        preview.src = imageUrl;
    }

    const action = row ? "Edit" : "Add";
    dialog.querySelector("h2").textContent = `${action} ${dialog.dataset.item_name}`;
    form.querySelector(".button.danger").hidden = !row;
}

document.querySelectorAll("button[command='show-modal']").forEach((openButton) => {
    openButton.addEventListener("click", () => prepareDialog(openButton));
});

function editButton(dialogId) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "button";
    button.textContent = "Edit";
    button.setAttribute("commandfor", dialogId);
    button.setAttribute("command", "show-modal");
    button.addEventListener("click", () => prepareDialog(button));
    return button;
}

function appendCells(row, values) {
    for (const value of values) {
        row.insertCell().textContent = value;
    }
}

function renderMemberRows(members) {
    const rows = members.map((member) => {
        const row = document.createElement("tr");
        row.dataset.member_id = member.member_id;
        row.dataset.first_name = member.first_name;
        row.dataset.last_name = member.last_name;
        row.dataset.sjsu_id = member.sjsu_id ?? "";
        row.dataset.discord_name = member.discord_name ?? "";
        row.dataset.school_year = member.school_year;
        row.dataset.email = member.email;
        row.dataset.join_date = member.join_date;
        appendCells(row, [
            `${member.first_name} ${member.last_name}`,
            member.sjsu_id ?? "",
            member.discord_name ?? "",
            member.school_year,
            member.email,
            formatDate(member.join_date),
        ]);
        row.insertCell().append(editButton("member-dialog"));
        return row;
    });
    document.getElementById("member-rows").replaceChildren(...rows);
}

// Search results only replace the table rows; the officer and routesetter
// dialogs keep the full member list in their dropdowns.
function renderMembers(members) {
    renderMemberRows(members);
    fillMemberSelects(members);
    if (memberSearch.value.trim()) {
        searchMembers().catch(showSearchError);
    }
}

function fillMemberSelects(members) {
    const options = members.map((member) => new Option(
        `${member.first_name} ${member.last_name}`,
        member.member_id,
    ));
    document.querySelectorAll("#officer-dialog select[name=member_id], #routesetter-dialog select[name=member_id]")
        .forEach((select) => {
            select.replaceChildren(...options.map((option) => option.cloneNode(true)));
        });
}

function renderEvents(events) {
    const rows = events.map((event) => {
        const row = document.createElement("tr");
        row.dataset.event_id = event.event_id;
        row.dataset.event_name = event.event_name;
        row.dataset.event_date = event.event_date;
        row.dataset.location = event.location;
        row.dataset.description = event.description ?? "";
        row.dataset.price = event.price;
        row.dataset.image_url = event.image_url ?? "";
        appendCells(row, [
            event.event_name,
            formatEventDate(event.event_date),
            event.location,
            formatPrice(event.price),
        ]);
        row.insertCell().append(editButton("event-dialog"));
        return row;
    });
    document.getElementById("event-rows").replaceChildren(...rows);
}

function renderOfficers(officers) {
    const rows = officers.map((officer) => {
        const row = document.createElement("tr");
        row.dataset.officer_id = officer.officer_id;
        row.dataset.member_id = officer.member_id;
        row.dataset.position = officer.position;
        row.dataset.image_url = officer.image_url ?? "";
        appendCells(row, [`${officer.first_name} ${officer.last_name}`, officer.position]);
        row.insertCell().append(editButton("officer-dialog"));
        return row;
    });
    document.getElementById("officer-rows").replaceChildren(...rows);
}

function renderRoutesetters(routesetters) {
    const rows = routesetters.map((routesetter) => {
        const row = document.createElement("tr");
        row.dataset.routesetter_id = routesetter.routesetter_id;
        row.dataset.member_id = routesetter.member_id;
        row.dataset.routesetting_name = routesetter.routesetting_name;
        row.dataset.image_url = routesetter.image_url ?? "";
        appendCells(row, [
            `${routesetter.first_name} ${routesetter.last_name}`,
            routesetter.routesetting_name,
        ]);
        row.insertCell().append(editButton("routesetter-dialog"));
        return row;
    });
    document.getElementById("routesetter-rows").replaceChildren(...rows);
}

let latestMemberSearch = 0;
let memberSearchTimer = null;

// The server runs the search as a SQL query (WHERE full name LIKE '%text%').
async function searchMembers() {
    const searchNumber = ++latestMemberSearch;
    const searchText = memberSearch.value.trim();
    const url = searchText ? `/api/club/members?search=${encodeURIComponent(searchText)}` : "/api/club/members";
    const members = await clubRequest(url);
    // Replies can arrive out of order while typing; only show the newest search.
    if (searchNumber === latestMemberSearch) {
        renderMemberRows(members);
    }
}

function showSearchError(error) {
    clubStatus.hidden = false;
    clubStatus.textContent = `Could not search members: ${error.message}`;
}

memberSearch.addEventListener("input", () => {
    clearTimeout(memberSearchTimer);
    // Wait for a pause in typing so each keystroke doesn't send its own query.
    memberSearchTimer = setTimeout(() => searchMembers().catch(showSearchError), 250);
});

async function clubRequest(url, options = {}) {
    const headers = { ...(window.authHeaders ? await window.authHeaders() : {}), ...options.headers };
    const response = await fetch(url, { ...options, headers });
    if (!response.ok) {
        const errorBody = await response.json().catch(() => ({}));
        throw new Error(errorBody.error ?? `Request failed with status ${response.status}.`);
    }
    return response.status === 204 ? null : response.json();
}

function accountSummary(account) {
    if (account?.loadError) {
        return account.loadError;
    }
    if (!account?.signedIn) {
        return "Sign in with the email on a member record to manage the club.";
    }
    if (!account.memberId) {
        return `${account.email} is signed in, but that email is not on the member list.`;
    }
    if (!account.isOfficer) {
        return `${account.name} is signed in. Only officers can manage the club.`;
    }
    const roles = account.isRoutesetter ? "an officer and a routesetter" : "an officer";
    return `${account.name} is signed in as ${roles}.`;
}

async function loadClub() {
    const [members, events, officers, routesetters] = await Promise.all([
        clubRequest("/api/club/members"),
        clubRequest("/api/club/events"),
        clubRequest("/api/club/officers"),
        clubRequest("/api/club/routesetters"),
    ]);
    renderMembers(members);
    renderEvents(events);
    renderOfficers(officers);
    renderRoutesetters(routesetters);
}

document.addEventListener("auth-ready", () => {
    const account = window.currentAccount;
    clubStatus.hidden = false;
    clubStatus.textContent = accountSummary(account);
    if (!account?.isOfficer) {
        return;
    }
    loadClub().catch((error) => {
        clubStatus.textContent = `Could not load the club lists: ${error.message}`;
    });
});

document.querySelectorAll(".form-dialog form").forEach((form) => {
    form.addEventListener("submit", async (submitEvent) => {
        submitEvent.preventDefault();
        const dialog = form.closest("dialog");
        const resource = RESOURCES[dialog.id];
        const formError = form.querySelector(".form-error");
        const recordId = form.elements[resource.idField].value;
        const action = submitEvent.submitter.value;
        let savedId = recordId;
        formError.hidden = true;

        if (action === "delete" && !confirm(`Remove this ${resource.label}?`)) {
            return;
        }

        try {
            if (action === "delete") {
                await clubRequest(`${resource.path}/${recordId}`, { method: "DELETE" });
            } else {
                const body = {};
                for (const fieldName of resource.fields) {
                    body[fieldName] = form.elements[fieldName].value;
                }
                if (recordId) {
                    await clubRequest(`${resource.path}/${recordId}`, {
                        method: "PUT",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify(body),
                    });
                } else {
                    const created = await clubRequest(resource.path, {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify(body),
                    });
                    savedId = created[resource.idField];
                }
                const imageFile = form.elements.image?.files?.[0];
                if (imageFile) {
                    const imageData = new FormData();
                    imageData.append("image", imageFile);
                    await clubRequest(`${resource.path}/${savedId}/image`, {
                        method: "POST",
                        body: imageData,
                    });
                }
            }
        } catch (error) {
            formError.textContent = error.message;
            formError.hidden = false;
            return;
        }

        dialog.close();
        try {
            await loadClub();
        } catch (error) {
            clubStatus.hidden = false;
            clubStatus.textContent = `Saved, but the lists could not refresh: ${error.message}`;
        }
    });
});
