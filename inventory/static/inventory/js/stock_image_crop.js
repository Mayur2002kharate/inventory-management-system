document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".stock-crop-image").forEach(function (image) {
        const applyCrop = function () {
            if (!image.naturalWidth || !image.naturalHeight) return;

            const frame = image.parentElement;
            const width = frame.clientWidth;
            const height = frame.clientHeight;
            const coverScale = Math.max(width / image.naturalWidth, height / image.naturalHeight);
            const zoom = Number(image.dataset.cropZoom) / 100;
            const imageWidth = image.naturalWidth * coverScale * zoom;
            const imageHeight = image.naturalHeight * coverScale * zoom;
            const cropX = Number(image.dataset.cropX) / 100;
            const cropY = Number(image.dataset.cropY) / 100;

            image.style.width = imageWidth + "px";
            image.style.height = imageHeight + "px";
            image.style.left = (width - imageWidth) * cropX + "px";
            image.style.top = (height - imageHeight) * cropY + "px";
        };

        image.addEventListener("load", applyCrop);
        if (image.complete) applyCrop();
    });
});
