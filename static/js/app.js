document.addEventListener("DOMContentLoaded", () => {
    const fileInput = document.getElementById("crop_image");
    const preview = document.getElementById("imagePreview");
    const fileName = document.getElementById("fileName");

    if (fileInput) {
        fileInput.addEventListener("change", () => {
            const file = fileInput.files && fileInput.files[0];
            if (!file) return;

            if (!["image/jpeg", "image/png"].includes(file.type)) {
                alert("Please select a JPG, JPEG or PNG image.");
                fileInput.value = "";
                return;
            }

            if (file.size > 10 * 1024 * 1024) {
                alert("Image must be smaller than 10 MB.");
                fileInput.value = "";
                return;
            }

            if (fileName) fileName.textContent = file.name;

            if (preview) {
                preview.src = URL.createObjectURL(file);
                preview.style.display = "block";
            }
        });
    }

    const uploadForm = document.getElementById("uploadForm");

    if (uploadForm) {
        uploadForm.addEventListener("submit", async (event) => {
            event.preventDefault();

            const farm = document.getElementById("farm_id");
            const image = document.getElementById("crop_image");
            const loading = document.getElementById("loadingMessage");
            const button = document.getElementById("analyzeButton");

            if (!farm || !farm.value) {
                alert("Please select a farm.");
                return;
            }

            if (!image || !image.files || !image.files.length) {
                alert("Please upload a crop image.");
                return;
            }

            if (loading) loading.style.display = "block";
            if (button) {
                button.disabled = true;
                button.textContent = "Analyzing...";
            }

            try {
                const response = await fetch(uploadForm.action, {
                    method: "POST",
                    body: new FormData(uploadForm)
                });

                const data = await response.json();

                if (!response.ok || !data.success) {
                    throw new Error(data.message || "Analysis failed.");
                }

                window.location.href =
                    data.redirect_url || `/results/${data.analysis_id}`;
            } catch (error) {
                console.error(error);
                alert(error.message || "Something went wrong while analyzing the image.");

                if (loading) loading.style.display = "none";
                if (button) {
                    button.disabled = false;
                    button.textContent = "🌾 Analyze Crop";
                }
            }
        });
    }
});
