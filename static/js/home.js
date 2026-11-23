const PLACEHOLDER_PHOTO = "/static/images/placeholder-photo.svg";
const PLACEHOLDER_AVATAR = "/static/images/avatar.svg";
const EVENT_DATE = { month: "long", day: "numeric", year: "numeric" };

const eventsStatus = document.getElementById("events-status");
const eventTrack = document.getElementById("event-track");
const eventDots = document.getElementById("event-dots");

let slideIndex = 0;

async function requestJson(url) {
    const response = await fetch(url);
    if (!response.ok) {
        throw new Error(`Request failed with status ${response.status}.`);
    }
    return response.json();
}

function personItem(name, role, imageUrl) {
    const item = document.createElement("li");
    const image = document.createElement("img");
    image.src = imageUrl || PLACEHOLDER_AVATAR;
    image.alt = "";
    image.width = 84;
    image.height = 84;
    const nameText = document.createElement("strong");
    nameText.textContent = name;
    const roleText = document.createElement("span");
    roleText.textContent = role;
    item.append(image, nameText, roleText);
    return item;
}

function renderPeople(listId, people, nameFor, roleFor) {
    const list = document.getElementById(listId);
    if (people.length === 0) {
        const empty = document.createElement("li");
        empty.textContent = "None yet.";
        list.replaceChildren(empty);
        return;
    }
    list.replaceChildren(...people.map((person) => personItem(
        nameFor(person),
        roleFor(person),
        person.image_url,
    )));
}

function eventImage(event) {
    const image = document.createElement("img");
    image.src = event.image_url || PLACEHOLDER_PHOTO;
    image.alt = `${event.event_name} poster`;
    image.width = 220;
    image.height = 275;
    if (!event.image_url) {
        return image;
    }
    const link = document.createElement("a");
    link.className = "preview-link";
    link.href = event.image_url;
    link.append(image);
    return link;
}

function infoRow(label, value) {
    const row = document.createElement("tr");
    const labelCell = document.createElement("td");
    labelCell.textContent = label;
    const valueCell = document.createElement("td");
    valueCell.append(value);
    row.append(labelCell, valueCell);
    return row;
}

function arrowButton(direction, onClick) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = `event-arrow ${direction}`;
    button.setAttribute("aria-label", direction === "next" ? "Next event" : "Previous event");
    button.addEventListener("click", onClick);
    return button;
}

function showSlide(index) {
    const slides = [...eventTrack.children];
    slideIndex = index;
    eventTrack.style.setProperty("--slide-index", String(index));
    slides.forEach((slide, slideNumber) => {
        slide.classList.toggle("is-current", slideNumber === index);
        const previous = slide.querySelector(".previous");
        const next = slide.querySelector(".next");
        if (previous) {
            previous.hidden = index === 0;
        }
        if (next) {
            next.hidden = index === slides.length - 1;
        }
    });
    [...eventDots.children].forEach((dot, dotNumber) => {
        dot.classList.toggle("is-current", dotNumber === index);
    });
}

function renderEvents(events) {
    if (events.length === 0) {
        eventsStatus.hidden = false;
        eventsStatus.textContent = "No events yet.";
        eventTrack.hidden = true;
        eventDots.hidden = true;
        eventTrack.replaceChildren();
        eventDots.replaceChildren();
        return;
    }

    const slides = events.map((event) => {
        const slide = document.createElement("article");
        slide.className = "event-slide";

        const table = document.createElement("table");
        table.className = "info-table";
        const titleRow = document.createElement("tr");
        const title = document.createElement("th");
        title.colSpan = 2;
        title.textContent = event.event_name;
        titleRow.append(title);
        const date = document.createElement("time");
        date.dateTime = event.event_date;
        date.textContent = new Date(event.event_date).toLocaleDateString("en-US", EVENT_DATE);
        table.append(titleRow, infoRow("Location", document.createTextNode(event.location)), infoRow("Date", date));

        slide.append(
            arrowButton("previous", () => showSlide(slideIndex - 1)),
            eventImage(event),
            table,
            arrowButton("next", () => showSlide(slideIndex + 1)),
        );
        return slide;
    });

    const dots = events.map((_event, index) => {
        const dot = document.createElement("button");
        dot.type = "button";
        dot.setAttribute("aria-label", `Event ${index + 1}`);
        dot.addEventListener("click", () => showSlide(index));
        return dot;
    });

    eventTrack.replaceChildren(...slides);
    eventDots.replaceChildren(...dots);
    eventsStatus.hidden = true;
    eventTrack.hidden = false;
    eventDots.hidden = events.length < 2;
    showSlide(0);
}

requestJson("/api/events")
    .then(renderEvents)
    .catch(() => {
        eventsStatus.textContent = "Could not load events.";
    });

requestJson("/api/officers")
    .then((officers) => {
        renderPeople(
            "officer-list",
            officers,
            (officer) => `${officer.first_name} ${officer.last_name}`,
            (officer) => officer.position,
        );
    })
    .catch(() => {
        document.getElementById("officer-list").textContent = "Could not load officers.";
    });

requestJson("/api/routesetters")
    .then((routesetters) => {
        renderPeople(
            "routesetter-list",
            routesetters,
            (routesetter) => routesetter.name,
            () => "Routesetter",
        );
    })
    .catch(() => {
        document.getElementById("routesetter-list").textContent = "Could not load routesetters.";
    });
