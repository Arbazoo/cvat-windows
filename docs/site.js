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

const galleryTrack = document.getElementById("gallery-track");
const galleryViewport = galleryTrack.parentElement;
const galleryToggle = document.getElementById("gallery-toggle");
const repeatedSequence = galleryTrack.firstElementChild.cloneNode(true);
repeatedSequence.hidden = true;
repeatedSequence.inert = true;
repeatedSequence.setAttribute("aria-hidden", "true");
galleryTrack.append(repeatedSequence);

const galleryVideos = [...galleryTrack.querySelectorAll("video")];
const nearbyVideos = new Set();
let galleryPlaying = false;

const toolDemo = document.getElementById("tool-demo");
const tools = document.querySelector(".showcase-tools");
const toolButtons = [...tools.querySelectorAll("button")];

function autoplayAllowed() {
  return !reducedMotion.matches && !navigator.connection?.saveData;
}

function updateGalleryVideo(video) {
  if (!galleryPlaying || !nearbyVideos.has(video)) {
    video.pause();
    return;
  }
  if (!video.getAttribute("src")) video.src = video.dataset.src;
  if (video.paused) video.play().catch(() => {});
}

function setGalleryPlaying(playing) {
  if (playing && repeatedSequence.hidden) {
    galleryViewport.scrollLeft = 0;
    repeatedSequence.hidden = false;
    galleryViewport.classList.add("is-looping");
  }
  galleryPlaying = playing;
  galleryTrack.classList.toggle("is-playing", playing);
  galleryToggle.textContent = playing ? "Pause gallery" : "Play gallery";
  galleryVideos.forEach(updateGalleryVideo);
}

const galleryObserver = new IntersectionObserver((entries) => {
  for (const { target, isIntersecting } of entries) {
    if (isIntersecting) nearbyVideos.add(target);
    else nearbyVideos.delete(target);
    updateGalleryVideo(target);
  }
}, { root: galleryViewport, rootMargin: "0px 280px" });
galleryVideos.forEach((video) => galleryObserver.observe(video));

galleryToggle.hidden = false;
galleryToggle.addEventListener("click", () => setGalleryPlaying(!galleryPlaying));
if (autoplayAllowed()) setGalleryPlaying(true);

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
    setGalleryPlaying(false);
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
