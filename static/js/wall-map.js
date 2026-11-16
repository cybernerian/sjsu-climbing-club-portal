// Stand-in for climbs that will be stored in the database. Each record is a
// marker someone placed on the wall map.
const climbs = [
    { id: "left-arete", name: "Left Arete", color: "#f2d230", x: 14.4, y: 43.8, routesetter: "Jane Doe", setOn: "2026-09-04", setOnLabel: "September 4, 2026", actualGrade: "V2", communityGrade: "V2", ascents: 18, notes: "High step to start." },
    { id: "blue-rail", name: "Blue Rail", color: "#3b6fe0", x: 18.4, y: 37.0, routesetter: "John Doe", setOn: "2026-09-11", setOnLabel: "September 11, 2026", actualGrade: "V3", communityGrade: "V4", ascents: 15, notes: "Stay low through the rail." },
    { id: "pink-pocket", name: "Pink Pocket", color: "#e86ab0", x: 21.0, y: 36.0, routesetter: "Alex Doe", setOn: "2026-09-18", setOnLabel: "September 18, 2026", actualGrade: "V4", communityGrade: "V4", ascents: 9, notes: "Pocket is sharper than it looks." },
    { id: "white-start", name: "White Start", color: "#f7f7f7", x: 24.0, y: 36.0, routesetter: "Jane Doe", setOn: "2026-09-18", setOnLabel: "September 18, 2026", actualGrade: "V1", communityGrade: "V1", ascents: 31, notes: "Good first climb on this wall." },
    { id: "green-rail", name: "Green Rail", color: "#3cbe55", x: 27.6, y: 36.0, routesetter: "John Doe", setOn: "2026-09-25", setOnLabel: "September 25, 2026", actualGrade: "V5", communityGrade: "V5", ascents: 7, notes: "Match the start holds." },
    { id: "purple-pinch", name: "Purple Pinch", color: "#7a3ec8", x: 31.2, y: 36.0, routesetter: "Alex Doe", setOn: "2026-10-02", setOnLabel: "October 2, 2026", actualGrade: "V6", communityGrade: "V6", ascents: 6, notes: "Pinch and rock over." },
    { id: "crimson-crack", name: "Crimson Crack", color: "#e23b3b", x: 38.6, y: 34.9, routesetter: "John Doe", setOn: "2026-10-20", setOnLabel: "October 20, 2026", actualGrade: "V7", communityGrade: "V8", ascents: 24, notes: "Features off, match start." },
    { id: "white-horn", name: "White Horn", color: "#f7f7f7", x: 43.6, y: 37.0, routesetter: "Jane Doe", setOn: "2026-10-09", setOnLabel: "October 9, 2026", actualGrade: "V3", communityGrade: "V3", ascents: 12, notes: "Use the horn, then move right." },
    { id: "blue-edge", name: "Blue Edge", color: "#3b6fe0", x: 46.0, y: 38.6, routesetter: "Alex Doe", setOn: "2026-10-09", setOnLabel: "October 9, 2026", actualGrade: "V4", communityGrade: "V5", ascents: 8, notes: "Edge is slopey at the lip." },
    { id: "black-jug", name: "Black Jug", color: "#161616", x: 48.2, y: 40.6, routesetter: "John Doe", setOn: "2026-10-16", setOnLabel: "October 16, 2026", actualGrade: "V2", communityGrade: "V2", ascents: 20, notes: "Big jug just over the lip." },
    { id: "red-undercling", name: "Red Undercling", color: "#e23b3b", x: 20.3, y: 59.3, routesetter: "Jane Doe", setOn: "2026-10-16", setOnLabel: "October 16, 2026", actualGrade: "V5", communityGrade: "V6", ascents: 5, notes: "Undercling, then a long move up." },
    { id: "purple-slab", name: "Purple Slab", color: "#7a3ec8", x: 26.0, y: 61.5, routesetter: "Alex Doe", setOn: "2026-10-23", setOnLabel: "October 23, 2026", actualGrade: "V1", communityGrade: "V2", ascents: 22, notes: "Trust the feet." },
    { id: "green-match", name: "Green Match", color: "#3cbe55", x: 35.3, y: 62.4, routesetter: "John Doe", setOn: "2026-10-23", setOnLabel: "October 23, 2026", actualGrade: "V6", communityGrade: "V6", ascents: 4, notes: "Match in the middle." },
    { id: "white-dish", name: "White Dish", color: "#f7f7f7", x: 41.6, y: 62.5, routesetter: "Jane Doe", setOn: "2026-10-30", setOnLabel: "October 30, 2026", actualGrade: "V3", communityGrade: "V3", ascents: 14, notes: "Dish is the crux." },
    { id: "blue-slab", name: "Blue Slab", color: "#3b6fe0", x: 45.5, y: 60.8, routesetter: "Alex Doe", setOn: "2026-10-30", setOnLabel: "October 30, 2026", actualGrade: "V3", communityGrade: "V3", ascents: 19, notes: "Smear up the right side." },
    { id: "yellow-lip", name: "Yellow Lip", color: "#f2d230", x: 48.3, y: 57.7, routesetter: "John Doe", setOn: "2026-11-02", setOnLabel: "November 2, 2026", actualGrade: "V8", communityGrade: "V8", ascents: 2, notes: "Turn the lip without the arete." },
    { id: "blue-traverse", name: "Blue Traverse", color: "#3b6fe0", x: 9.5, y: 68.9, routesetter: "Jane Doe", setOn: "2026-09-08", setOnLabel: "September 8, 2026", actualGrade: "V0", communityGrade: "V1", ascents: 40, notes: "Start of the traverse." },
    { id: "red-rail", name: "Red Rail", color: "#e23b3b", x: 16.5, y: 73.6, routesetter: "John Doe", setOn: "2026-09-08", setOnLabel: "September 8, 2026", actualGrade: "V2", communityGrade: "V2", ascents: 27, notes: "Hands stay on the rail." },
    { id: "white-foot", name: "White Foot", color: "#f7f7f7", x: 25.0, y: 75.3, routesetter: "Alex Doe", setOn: "2026-09-15", setOnLabel: "September 15, 2026", actualGrade: "V1", communityGrade: "V1", ascents: 33, notes: "Small foothold, easy hands." },
    { id: "purple-overhang", name: "Purple Overhang", color: "#7a3ec8", x: 35.3, y: 74.7, routesetter: "Jane Doe", setOn: "2026-09-22", setOnLabel: "September 22, 2026", actualGrade: "V5", communityGrade: "V5", ascents: 11, notes: "Steep for two moves." },
    { id: "green-ramp", name: "Green Ramp", color: "#3cbe55", x: 48.0, y: 71.6, routesetter: "John Doe", setOn: "2026-09-29", setOnLabel: "September 29, 2026", actualGrade: "V4", communityGrade: "V4", ascents: 16, notes: "Follow the ramp right." },
    { id: "pink-crimp", name: "Pink Crimp", color: "#e86ab0", x: 59.2, y: 70.5, routesetter: "Alex Doe", setOn: "2026-10-06", setOnLabel: "October 6, 2026", actualGrade: "V6", communityGrade: "V7", ascents: 5, notes: "Crimp just before the notch." },
    { id: "black-notch", name: "Black Notch", color: "#161616", x: 65.2, y: 73.8, routesetter: "John Doe", setOn: "2026-10-06", setOnLabel: "October 6, 2026", actualGrade: "V3", communityGrade: "V4", ascents: 13, notes: "Sit in the notch, then stand." },
    { id: "white-jug", name: "White Jug", color: "#f7f7f7", x: 71.1, y: 74.4, routesetter: "Jane Doe", setOn: "2026-10-13", setOnLabel: "October 13, 2026", actualGrade: "V1", communityGrade: "V0", ascents: 29, notes: "Rest jug." },
    { id: "blue-finish", name: "Blue Finish", color: "#3b6fe0", x: 80.4, y: 74.8, routesetter: "Alex Doe", setOn: "2026-10-13", setOnLabel: "October 13, 2026", actualGrade: "V4", communityGrade: "V4", ascents: 10, notes: "Last hard move on the traverse." },
    { id: "black-point", name: "Black Point", color: "#161616", x: 87.4, y: 76.8, routesetter: "John Doe", setOn: "2026-10-27", setOnLabel: "October 27, 2026", actualGrade: "V2", communityGrade: "V2", ascents: 17, notes: "Downclimb starts here." },
    { id: "yellow-exit", name: "Yellow Exit", color: "#f2d230", x: 92.8, y: 76.1, routesetter: "Jane Doe", setOn: "2026-10-27", setOnLabel: "October 27, 2026", actualGrade: "V0", communityGrade: "V0", ascents: 36, notes: "Easy exit on the right." },
];

const markersRoot = document.getElementById("climb-markers");

function showClimb(climb) {
    document.getElementById("climb-name").textContent = climb.name;
    document.getElementById("climb-routesetter").textContent = climb.routesetter;
    const setOn = document.getElementById("climb-set-on");
    setOn.dateTime = climb.setOn;
    setOn.textContent = climb.setOnLabel;
    document.getElementById("climb-actual-grade").textContent = climb.actualGrade;
    document.getElementById("climb-community-grade").textContent = climb.communityGrade;
    document.getElementById("climb-ascents").textContent = String(climb.ascents);
    document.getElementById("climb-notes").textContent = climb.notes;

    const editForm = document.querySelector("#edit-climb-dialog form");
    if (editForm) {
        editForm.elements.climb_name.value = climb.name;
        editForm.elements.routesetter_name.value = climb.routesetter;
        editForm.elements.actual_grade.value = climb.actualGrade;
        editForm.elements.notes.value = climb.notes;
    }

    markersRoot.querySelectorAll(".climb-marker").forEach((marker) => {
        marker.setAttribute("aria-pressed", marker.dataset.id === climb.id ? "true" : "false");
    });
}

function addClimbMarkers(climbList) {
    climbList.forEach((climb) => {
        const marker = document.createElement("button");
        marker.type = "button";
        marker.className = "climb-marker";
        marker.dataset.id = climb.id;
        marker.style.left = `${climb.x}%`;
        marker.style.top = `${climb.y}%`;
        marker.style.background = climb.color;
        marker.setAttribute("aria-label", climb.name);
        marker.setAttribute("aria-pressed", "false");
        marker.addEventListener("click", () => showClimb(climb));
        markersRoot.append(marker);
    });
}

if (markersRoot) {
    addClimbMarkers(climbs);
    showClimb(climbs.find((climb) => climb.id === "crimson-crack") || climbs[0]);
}
