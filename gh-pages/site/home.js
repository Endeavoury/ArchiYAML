// The former root viewer accepted both #view/id and bare #id bookmarks.
function followBookmark() {
  const hash = location.hash;
  if (hash && !document.getElementById(hash.slice(1))) {
    const demo = new URL("google/", location.href);
    demo.search = location.search;
    demo.hash = hash;
    location.replace(demo.href);
  }
}
followBookmark();
window.addEventListener("hashchange", followBookmark);

const menu = document.getElementById("menu");
menu.hidden = false;
menu.addEventListener("click", () => {
  menu.setAttribute(
    "aria-expanded",
    menu.getAttribute("aria-expanded") !== "true",
  );
});
document
  .querySelector("nav")
  .addEventListener("click", () => menu.setAttribute("aria-expanded", "false"));
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && menu.getAttribute("aria-expanded") === "true") {
    menu.setAttribute("aria-expanded", "false");
    menu.focus();
  }
});

// Each step follows one relationship in docs/demo/orders.yaml.
const elements = {
  reliable: ["motivation", "Goal", "Reliable deliveries"],
  delivery: ["strategy", "Capability", "Delivery management"],
  fulfill: ["business", "BusinessProcess", "Fulfill order"],
  tracking: ["application", "ApplicationService", "Order tracking"],
  runtime: ["technology", "Node", "Tracking runtime"],
};
const steps = [
  [
    "achieves",
    "Realization",
    "delivery",
    "reliable",
    "Managing deliveries helps the business meet its goal of reliable deliveries.",
  ],
  [
    "implements",
    "Realization",
    "fulfill",
    "delivery",
    "Fulfilling orders puts the delivery management capability into practice.",
  ],
  [
    "supports",
    "Serving",
    "tracking",
    "fulfill",
    "The fulfillment process uses the tracking service to follow an order.",
  ],
  [
    "hosts",
    "Realization",
    "runtime",
    "tracking",
    "The tracking service depends on its runtime. An outage here can affect fulfillment.",
  ],
];
const levels = document.querySelectorAll(".switch button");
const nodes = document.querySelectorAll(".node");
levels.forEach((button, index) => {
  button.addEventListener("click", () => {
    levels.forEach((level) =>
      level.setAttribute("aria-pressed", level === button),
    );
    const [, type, source, target, description] = steps[index];
    document.querySelectorAll(".editor code span").forEach((value, i) => {
      value.textContent = steps[index][i];
    });
    [source, target].forEach((ref, i) => {
      const [group, kind, name] = elements[ref];
      nodes[i].className = "node " + group;
      nodes[i].querySelector("small").textContent = kind;
      nodes[i].querySelector("strong").textContent = name;
    });
    document.querySelector(".connector").textContent = type;
    document.getElementById("description").textContent = description;
  });
});
document.querySelector(".switch").hidden = false;

const copy = document.getElementById("copy");
if (navigator.clipboard) {
  copy.hidden = false;
  copy.addEventListener("click", async () => {
    const code = document.querySelector(".terminal code");
    const label = copy.querySelector("span");
    try {
      await navigator.clipboard.writeText(code.textContent);
      label.textContent = "Copied";
    } catch {
      window.getSelection().selectAllChildren(code);
      label.textContent = "Select and copy";
    }
    setTimeout(() => (label.textContent = "Copy"), 2500);
  });
}
