const video = document.getElementById("annotation-demo");
const demoToggle = document.getElementById("demo-toggle");
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

function updateDemoButton() {
  demoToggle.textContent = video.paused ? "Play demo" : "Pause demo";
}

function playDemo() {
  video.play().catch(updateDemoButton);
}

demoToggle.hidden = false;
demoToggle.addEventListener("click", () => {
  if (video.paused) {
    playDemo();
  } else {
    video.pause();
  }
});
video.addEventListener("play", updateDemoButton);
video.addEventListener("pause", updateDemoButton);
reducedMotion.addEventListener("change", (event) => {
  if (event.matches) video.pause();
});
if (!reducedMotion.matches && !navigator.connection?.saveData) {
  playDemo();
}

const copy = document.getElementById("copy-command");
const command = document.getElementById("launch-command");
const copyStatus = document.getElementById("copy-status");
let copyReset;

copy.hidden = false;
copy.addEventListener("click", async () => {
  clearTimeout(copyReset);
  try {
    await navigator.clipboard.writeText(command.textContent);
    copy.textContent = "Copied";
    copyStatus.textContent = "Launch command copied.";
  } catch {
    const range = document.createRange();
    range.selectNodeContents(command);
    const selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    copy.textContent = "Selected";
    copyStatus.textContent = "Command selected. Press Ctrl+C to copy.";
  }
  copyReset = setTimeout(() => {
    copy.textContent = "Copy";
    copyStatus.textContent = "";
  }, 2500);
});
