// Each table row stores its values as data-* attributes named after the form
// fields, so an Edit button fills the dialog from its row. Buttons outside a
// row open the same dialog empty, for adding.
function prepareDialog(openButton) {
    const dialog = document.getElementById(openButton.getAttribute("commandfor"));
    const form = dialog.querySelector("form");
    const row = openButton.closest("tr");

    form.reset();
    if (row) {
        for (const [fieldName, fieldValue] of Object.entries(row.dataset)) {
            form.elements[fieldName].value = fieldValue;
        }
    }

    const action = row ? "Edit" : "Add";
    dialog.querySelector("h2").textContent = `${action} ${dialog.dataset.item_name}`;
    form.querySelector(".button.danger").hidden = !row;
}

document.querySelectorAll("button[command='show-modal']").forEach((openButton) => {
    openButton.addEventListener("click", () => prepareDialog(openButton));
});
