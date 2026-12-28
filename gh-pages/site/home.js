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
const atlas = story.querySelector(".atlas");
const chapters = [...story.querySelectorAll(".chapter")];
const links = [...story.querySelectorAll(".timeline a")];

function play() {
  const art = atlas.contentDocument;
  const stack = art?.getElementById("plates");
  if (!stack || story.classList.contains("playing")) return;
  if (!window.matchMedia || window.matchMedia("(max-height: 570px)").matches)
    return;

  // SVG paints the front (top) layer last. Read in narrative order instead.
  const plates = [...stack.children].reverse();
  if (plates.length !== links.length) return;
  const labels = art.getElementById("labels");
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const pin = story.querySelector(".pin");
  const stops = document.createElement("div");
  stops.className = "stops";
  for (const chapter of chapters.slice(1)) {
    const anchor = document.createElement("div");
    anchor.id = chapter.id;
    chapter.removeAttribute("id");
    stops.append(anchor);
  }
  story.append(stops);
  story.classList.add("playing");

  const clamp = (n) => Math.min(1, Math.max(0, n));
  let previous = -1;
  let queued = false;
  function paint() {
    queued = false;
    const distance =
      pin.getBoundingClientRect().top - story.getBoundingClientRect().top;
    const position = clamp(distance / stops.offsetHeight) * plates.length;
    const start = Math.floor(position);
    // Pause on each illustration before the next sheet moves into place.
    const t = clamp((position - start - 0.13) / 0.74);
    const step = reduced.matches
      ? Math.round(position)
      : start + t * t * (3 - 2 * t);
    const current = Math.round(step);
    // Keep the text legible even when a trackpad stops mid-transition.
    if (previous === step) return;
    previous = step;
    const open = clamp(step);
    labels.setAttribute("opacity", 1 - open);
    plates.forEach((plate, i) => {
      const offset = i - Math.max(0, step - 1);
      const focus = clamp(1 - Math.abs(offset));
      const size = 0.88 + 0.39 * focus;
      const x = 310 + 50 * open;
      const y = (119 + i * 77) * (1 - open) + (372 + 355 * offset) * open;
      const sx = (i ? 0.94 : 0.87) * (1 - open) + size * open;
      const sy = (i ? 0.59 : 0.56) * (1 - open) + size * open;
      plate.setAttribute(
        "transform",
        `translate(${x} ${y}) scale(${sx} ${sy})`,
      );
      plate.setAttribute("opacity", 1 - open * (1 - focus) * 0.89);
      const link = links[i];
      if (current === i + 1) link.setAttribute("aria-current", "step");
      else link.removeAttribute("aria-current");
      link.style.setProperty("--progress", clamp(position - i) * 100 + "%");
    });
    chapters.forEach((chapter, i) => {
      chapter.inert = i !== current;
      chapter.style.visibility = i === current ? "visible" : "hidden";
      chapter.style.opacity = 1 - clamp(Math.abs(step - i)) * 0.75;
      chapter.style.transform = `translateY(${(i - step) * 70}px)`;
    });
  }
  function schedule() {
    if (queued) return;
    queued = true;
    window.requestAnimationFrame(paint);
  }
  window.addEventListener("scroll", schedule, { passive: true });
  window.addEventListener("resize", schedule);
  reduced.addEventListener("change", schedule);
  // A direct chapter link may have been resolved before the SVG was ready.
  if (location.hash)
    document
      .getElementById(location.hash.slice(1))
      ?.scrollIntoView({ behavior: "instant" });
  paint();
}
atlas.addEventListener("load", play);
play();
