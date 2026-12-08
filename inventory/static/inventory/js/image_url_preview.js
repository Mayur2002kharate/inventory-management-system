document.addEventListener("DOMContentLoaded", function () {
    function getImageUrl(value) {
        try {
            const parsedUrl = new URL(value);
            if (parsedUrl.protocol !== "http:" && parsedUrl.protocol !== "https:") return null;
            if (parsedUrl.hostname === "drive.google.com" || parsedUrl.hostname === "www.drive.google.com") {
                const pathParts = parsedUrl.pathname.split("/").filter(Boolean);
                let fileId = null;
                if (pathParts.length >= 3 && pathParts[0] === "file" && pathParts[1] === "d") {
                    fileId = pathParts[2];
                } else {
                    fileId = parsedUrl.searchParams.get("id");
                }
                if (fileId) {
                    return "https://drive.google.com/thumbnail?id=" + encodeURIComponent(fileId) + "&sz=w200";
                }
            }
            return parsedUrl.href;
        } catch {
            return null;
        }
    }

    function renderPreview(input, preview, altText, cropX, cropY, zoom, width, height) {
        while (preview.firstChild) {
            preview.removeChild(preview.firstChild);
        }
        const value = input.value.trim();
        if (!value) return;
        const imageUrl = getImageUrl(value);
        if (!imageUrl) return;
        const image = document.createElement("img");
        image.src = imageUrl;
        image.alt = altText;
        image.style.position = "absolute";

        const cropFrame = document.createElement("div");
        cropFrame.style.width = width + "px";
        cropFrame.style.height = height + "px";
        cropFrame.style.maxWidth = "100%";
        cropFrame.style.position = "relative";
        cropFrame.style.overflow = "hidden";
        cropFrame.style.marginTop = "8px";
        cropFrame.style.borderRadius = "4px";
        cropFrame.appendChild(image);
        preview.appendChild(cropFrame);

        const applyCrop = function () {
            if (!image.naturalWidth || !image.naturalHeight) return;
            const coverScale = Math.max(width / image.naturalWidth, height / image.naturalHeight);
            const scale = coverScale * (Number(zoom.value) / 100);
            const imageWidth = image.naturalWidth * scale;
            const imageHeight = image.naturalHeight * scale;
            image.style.width = imageWidth + "px";
            image.style.height = imageHeight + "px";
            image.style.left = (width - imageWidth) * (Number(cropX.value) / 100) + "px";
            image.style.top = (height - imageHeight) * (Number(cropY.value) / 100) + "px";
        };
        image.addEventListener("load", applyCrop);
        if (image.complete) applyCrop();
    }

    [
        ["id_logo", "company-logo-preview", "Company logo preview", "id_logo_crop_x", "id_logo_crop_y", "id_logo_crop_zoom", 240, 120],
        ["id_image", "product-image-preview", "Product image preview", "id_image_crop_x", "id_image_crop_y", "id_image_crop_zoom", 120, 120],
    ].forEach(function ([inputId, previewId, altText, cropXId, cropYId, zoomId, width, height]) {
        const input = document.getElementById(inputId);
        const preview = document.getElementById(previewId);
        const cropX = document.getElementById(cropXId);
        const cropY = document.getElementById(cropYId);
        const zoom = document.getElementById(zoomId);
        if (!input || !preview || !cropX || !cropY || !zoom) return;

        const zoomValue = document.createElement("output");
        zoomValue.htmlFor = zoomId;
        zoomValue.textContent = zoom.value + "%";
        zoomValue.style.marginLeft = "8px";
        zoom.insertAdjacentElement("afterend", zoomValue);

        const updatePreview = function () {
            zoomValue.textContent = zoom.value + "%";
            renderPreview(input, preview, altText, cropX, cropY, zoom, width, height);
        };
        input.addEventListener("input", updatePreview);
        cropX.addEventListener("input", updatePreview);
        cropY.addEventListener("input", updatePreview);
        zoom.addEventListener("input", updatePreview);
        updatePreview();
    });

    function setupImagePreview(inputId, previewId, altText, maxWidth, maxHeight) {
        const input = document.getElementById(inputId);
        const preview = document.getElementById(previewId);
        if (!input || !preview) return;

        const updatePreview = function () {
            while (preview.firstChild) {
                preview.removeChild(preview.firstChild);
            }
            const imageUrl = getImageUrl(input.value.trim());
            if (!imageUrl) return;
            const image = document.createElement("img");
            image.src = imageUrl;
            image.alt = altText;
            image.style.maxWidth = maxWidth + "px";
            image.style.maxHeight = maxHeight + "px";
            image.style.objectFit = "contain";
            image.style.marginTop = "8px";
            preview.appendChild(image);
        };
        input.addEventListener("input", updatePreview);
        updatePreview();
    }

    setupImagePreview(
        "id_signature_image",
        "company-signature-preview",
        "Company signature preview",
        240,
        100
    );
    setupImagePreview(
        "id_payment_qr_image",
        "company-payment-qr-preview",
        "Payment QR code preview",
        180,
        180
    );
});
