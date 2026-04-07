/* ===== Real-time Prediction ===== */
function updatePrediction() {
    fetch("/get_prediction")
    .then(res => res.json())
    .then(data => {
        document.getElementById("prediction").innerText = data.current_sign;
        document.getElementById("sentence").innerText = data.sentence;
    });
}
setInterval(updatePrediction, 1000);

/* ===== Speak Sentence ===== */
function speakSentence() {
    const text = document.getElementById("sentence").innerText;
    if (text.trim() !== "") {
        let speech = new SpeechSynthesisUtterance(text);
        window.speechSynthesis.cancel();
        window.speechSynthesis.speak(speech);
    }
}

/* ===== Restart Camera ===== */
function restartCamera() {
    fetch("/clear_sentence").then(() => {
        document.getElementById("sentence").innerText = "";
        location.reload();  // reload will restart camera
    });
}

/* ===== Speech-to-Text ===== */
let recognition;
const startBtn = document.getElementById("startSpeechBtn");
const stopBtn = document.getElementById("stopSpeechBtn");
const speechOutput = document.getElementById("speechOutput");

if ('webkitSpeechRecognition' in window) {
    recognition = new webkitSpeechRecognition();
    recognition.lang = 'en-US';
    recognition.continuous = true;

    recognition.onresult = function(event) {
        const transcript = event.results[event.results.length-1][0].transcript;
        speechOutput.innerText = transcript;
    }

    recognition.onerror = function(event) {
        console.error("Speech recognition error:", event.error);
    }

    recognition.onend = function() {
        console.log("Speech recognition stopped.");
    }
} else {
    alert("Speech Recognition not supported in your browser.");
}

// Start/Stop buttons
startBtn.addEventListener("click", ()=>{ if(recognition) recognition.start(); });
stopBtn.addEventListener("click", ()=>{ if(recognition) recognition.stop(); });