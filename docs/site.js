const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
const header = document.getElementById("site-header");
const hero = document.getElementById("overview");
const announcement = document.getElementById("announcement");
const closeAnnouncement = announcement.querySelector("button");
const menu = document.querySelector(".menu-toggle");
const nav = document.getElementById("nav-links");

function updateHeader() {
  header.classList.toggle("is-light", hero.getBoundingClientRect().bottom <= header.offsetHeight);
}

closeAnnouncement.hidden = false;
closeAnnouncement.addEventListener("click", () => {
  announcement.hidden = true;
  header.querySelector(".brand").focus();
  updateHeader();
});
window.addEventListener("scroll", updateHeader, { passive: true });
window.addEventListener("resize", updateHeader);
updateHeader();

function setMenu(open) {
  nav.classList.toggle("is-open", open);
  menu.setAttribute("aria-expanded", String(open));
  menu.setAttribute("aria-label", open ? "Close navigation" : "Open navigation");
}

menu.hidden = false;
menu.closest(".navbar").classList.add("is-enhanced");
menu.addEventListener("click", () => setMenu(!nav.classList.contains("is-open")));
nav.addEventListener("click", (event) => {
  if (event.target.closest("a")) setMenu(false);
});
header.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && nav.classList.contains("is-open")) {
    setMenu(false);
    menu.focus();
  }
});

const galleryVideos = [...document.querySelectorAll(".gallery video")];
const galleryToggle = document.getElementById("gallery-toggle");
const toolDemo = document.getElementById("tool-demo");
const tools = document.querySelector(".showcase-tools");
const toolButtons = [...tools.querySelectorAll("button")];

function autoplayAllowed() {
  return !reducedMotion.matches && !navigator.connection?.saveData;
}

function updateGalleryToggle() {
  galleryToggle.textContent = galleryVideos.some((video) => !video.paused) ? "Pause gallery" : "Play gallery";
}

function playGallery() {
  for (const video of galleryVideos) {
    if (!video.getAttribute("src")) video.src = video.dataset.src;
    video.play().catch(updateGalleryToggle);
  }
}

galleryToggle.hidden = false;
for (const video of galleryVideos) {
  video.addEventListener("play", updateGalleryToggle);
  video.addEventListener("pause", updateGalleryToggle);
}
galleryToggle.addEventListener("click", () => {
  if (galleryVideos.some((video) => !video.paused)) {
    galleryVideos.forEach((video) => video.pause());
  } else {
    playGallery();
  }
});
if (autoplayAllowed()) playGallery();

tools.hidden = false;
for (const button of toolButtons) {
  button.addEventListener("click", () => {
    if (button.getAttribute("aria-pressed") === "true") return;
    for (const candidate of toolButtons) {
      candidate.setAttribute("aria-pressed", String(candidate === button));
    }
    toolDemo.poster = button.dataset.poster;
    toolDemo.src = button.dataset.src;
    toolDemo.setAttribute("aria-label", button.textContent);
    toolDemo.load();
    if (autoplayAllowed()) toolDemo.play().catch(() => {});
  });
}

const toolObserver = new IntersectionObserver(([entry]) => {
  if (!entry.isIntersecting) return;
  toolObserver.disconnect();
  if (autoplayAllowed()) toolDemo.play().catch(() => {});
});
toolObserver.observe(toolDemo);
reducedMotion.addEventListener("change", (event) => {
  if (event.matches) {
    galleryVideos.forEach((video) => video.pause());
    toolDemo.pause();
  }
});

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
