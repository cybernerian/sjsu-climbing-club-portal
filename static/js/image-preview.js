const imagePreviewDialog = document.querySelector(".image-preview");
const imagePreviewImage = imagePreviewDialog?.querySelector("img");

document.addEventListener("click", (clickEvent) => {
    const previewLink = clickEvent.target.closest(".preview-link");
    if (!previewLink || !imagePreviewDialog || !imagePreviewImage) {
        return;
    }
    clickEvent.preventDefault();
    imagePreviewImage.src = previewLink.href;
    imagePreviewImage.alt = previewLink.querySelector("img")?.alt ?? "";
    imagePreviewDialog.showModal();
});

imagePreviewDialog?.addEventListener("click", () => imagePreviewDialog.close());
