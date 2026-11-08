const imagePreviewDialog = document.querySelector(".image-preview");
const imagePreviewImage = imagePreviewDialog.querySelector("img");

document.querySelectorAll(".preview-link").forEach((previewLink) => {
    previewLink.addEventListener("click", (clickEvent) => {
        clickEvent.preventDefault();
        imagePreviewImage.src = previewLink.href;
        imagePreviewImage.alt = previewLink.querySelector("img").alt;
        imagePreviewDialog.showModal();
    });
});

imagePreviewDialog.addEventListener("click", () => imagePreviewDialog.close());
