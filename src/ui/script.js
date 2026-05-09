let targetPhrase = "";
let currentInput = "";

function setChallenge(phrase) {
    targetPhrase = phrase;
    document.getElementById('target-phrase').innerText = phrase;
}

function setStatus(text, color) {
    const statusEl = document.getElementById('status');
    statusEl.innerText = text;
    if (color) statusEl.style.color = color;
}

window.addEventListener('keydown', (e) => {
    if (e.key === 'F5' || (e.ctrlKey && e.key === 'r')) e.preventDefault();

    if (e.key === 'Enter') {
        window.pywebview.api.verify(currentInput);
    } else if (e.key === 'Backspace') {
        currentInput = currentInput.slice(0, -1);
    } else if (e.key.length === 1) {
        currentInput += e.key.toUpperCase();
    }
    
    document.getElementById('user-input').innerText = currentInput;
});

function clearInput() {
    currentInput = "";
    document.getElementById('user-input').innerText = "";
}