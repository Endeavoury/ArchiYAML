// Preserve bookmarks from the earlier single-demo and single-page sites.
function followBookmark() {
  const hash = location.hash;
  if (!hash || document.getElementById(hash.slice(1))) return;
  const legacy = {
    "#features": "features/",
    "#start": "documentation/docs/getting-started.html",
  };
  if (legacy[hash]) {
    const link = document.querySelector(`header a[href$="${legacy[hash]}"]`);
    location.replace(link.href);
  } else {
    const demo = new URL("google/", location.href);
    demo.search = location.search;
    demo.hash = hash;
    location.replace(demo.href);
  }
}
followBookmark();
window.addEventListener("hashchange", followBookmark);

const story = document.querySelector(".story");
const pin = story.querySelector(".pin");
const chapters = [...story.querySelectorAll(".chapter")];
const links = [...story.querySelectorAll(".timeline a")];
const stops = document.createElement("div");
stops.className = "stops";
for (const chapter of chapters.slice(1)) {
  stops.append(document.createElement("div"));
}

// Native anchors and normal page scrolling also work before the script loads.
// In the pinned layout each anchor marks the centre of a chapter's scroll range.
function setPinned(enabled) {
  if (enabled === stops.isConnected) return;
  for (const [i, stop] of [...stops.children].entries()) {
    const chapter = chapters[i + 1];
    const [from, to] = enabled ? [chapter, stop] : [stop, chapter];
    to.id = from.id;
    from.removeAttribute("id");
  }
  if (enabled) story.append(stops);
  else {
    stops.remove();
    for (const chapter of chapters) chapter.inert = false;
  }
}

let current = -1;
let queued = false;
function paint() {
  queued = false;
  if (!stops.isConnected) return;
  const distance =
    pin.getBoundingClientRect().top - story.getBoundingClientRect().top;
  const last = chapters.length - 1;
  if (!stops.offsetHeight) return;
  const index = Math.min(
    last,
    Math.max(0, Math.round((distance * last) / stops.offsetHeight)),
  );
  if (current === index) return;

  // Animate to a complete scene even when scrolling stops between two anchors.
  if (current !== -1) story.classList.add("ready");
  chapters.forEach((chapter, i) => {
    chapter.inert = i !== index;
    chapter.classList.toggle("current", i === index);
    chapter.classList.toggle("past", i < index);
    if (i === index) links[i].setAttribute("aria-current", "step");
    else links[i].removeAttribute("aria-current");
  });
  current = index;
}

function schedule() {
  if (queued || !stops.isConnected) return;
  queued = true;
  window.requestAnimationFrame(paint);
}

function layout() {
  const wasPinned = stops.isConnected;
  const inStory = story.getBoundingClientRect().bottom > pin.clientHeight / 2;
  story.classList.add("playing");
  // Check real typography after zoom, rotation and font loading. Keep a normal,
  // illustrated article on short screens or when larger text needs more room.
  const fits = chapters.every((chapter) => {
    const text = chapter.querySelector(".narrative");
    const art = chapter.querySelector(".atlas");
    return (
      text.offsetHeight <= chapter.clientHeight &&
      text.scrollWidth <= text.clientWidth + 1 &&
      art.clientHeight >= 145
    );
  });
  story.classList.toggle("playing", fits);
  setPinned(fits);
  if (wasPinned !== fits) {
    story.classList.remove("ready");
    const target = current > 0 ? links[current].hash : location.hash;
    if (target && inStory)
      document
        .getElementById(target.slice(1))
        ?.scrollIntoView({ behavior: "instant" });
    current = -1;
  }
  paint();
}

if (window.CSS?.supports("height", "100svh")) {
  layout();
  window.addEventListener("scroll", schedule, { passive: true });
  window.addEventListener("resize", layout);
  document.fonts?.ready.then(layout);
}
