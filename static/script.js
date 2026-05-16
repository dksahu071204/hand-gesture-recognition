// =========================
// script.js (FULL CORRECTED)
// =========================




// CAMERA
const video = document.getElementById("video");

let gestureInterval = null;


// START DETECTION
function startDetection() {

    // Hide start page
    document.getElementById("startSection").style.display = "none";

    // Show camera
    document.getElementById("cameraSection").style.display = "block";

    // Start Flask video feed
    video.src = "/video";

    // Prevent multiple intervals
    if (gestureInterval) {
        clearInterval(gestureInterval);
    }

    gestureInterval = setInterval(async () => {
        try {
            let res = await fetch("/gesture");
            let data = await res.json();

            if (data.gesture === "No Hand Detected") {
                document.getElementById("gesture").innerText =
                    "No Hand Detected";

                document.getElementById("gesture").style.color =
                    "red";

            } else {
                document.getElementById("gesture").innerText =
                    data.gesture;

                document.getElementById("gesture").style.color =
                    "lime";
            }

        } catch (error) {

            document.getElementById("gesture").innerText =
                "No Hand Detected";

            document.getElementById("gesture").style.color =
                "red";
        }

    }, 500);
}


// STOP CAMERA
function stopCamera() {

    video.src = "";

    document.getElementById("cameraSection").style.display = "none";

    document.getElementById("startSection").style.display = "block";

    if (gestureInterval) {
        clearInterval(gestureInterval);
    }
}


// SNAPSHOT
function takeSnapshot() {

    const img = document.getElementById("video");
    const canvas = document.getElementById("canvas");
    const ctx = canvas.getContext("2d");

    canvas.width = img.clientWidth;
    canvas.height = img.clientHeight;

    ctx.drawImage(
        img,
        0,
        0,
        canvas.width,
        canvas.height
    );

    const imageURL = canvas.toDataURL("image/jpeg");

    const a = document.createElement("a");

    a.href = imageURL;

    a.download = "snapshot.jpg";

    a.click();
}


// FULLSCREEN
function fullscreen() {
    video.requestFullscreen();
}
// CONTACT FORM SUCCESS MESSAGE
const form = document.getElementById("contactForm");

if (form) {
    form.addEventListener("submit", function (e) {
        e.preventDefault();

        const msg = document.getElementById("successMsg");

        if (msg) {
            msg.style.display = "block";
        }

        this.reset();
    });
}