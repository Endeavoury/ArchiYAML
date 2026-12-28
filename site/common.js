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

for (const copy of document.querySelectorAll(".copy")) {
  if (!navigator.clipboard) continue;
  copy.hidden = false;
  copy.addEventListener("click", async () => {
    const code = copy.closest(".terminal").querySelector("code");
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

const library = document.querySelector(".library");
if (library) {
  const search = library.querySelector("input");
  search.closest("label").hidden = false;
  function filter() {
    const terms = search.value.toLowerCase().trim().split(/\s+/);
    let count = 0;
    for (const section of library.querySelectorAll("section")) {
      const previous = count;
      for (const card of section.querySelectorAll(".catalog a")) {
        const text = card.textContent.toLowerCase();
        card.hidden = !terms.every((term) => text.includes(term));
        if (!card.hidden) count++;
      }
      section.hidden = previous === count;
    }
    library.querySelector('[role="status"]').textContent = count
      ? count + (count === 1 ? " document" : " documents")
      : "No results. Try a different title or file path.";
  }
  search.addEventListener("input", filter);
  filter();
}

const tabs = document.querySelectorAll(".layers a");
if (tabs.length) {
  function showExample() {
    const selected =
      [...tabs].find((tab) => tab.hash === location.hash) ?? tabs[0];
    for (const tab of tabs) {
      document.getElementById(tab.hash.slice(1)).hidden = tab !== selected;
      if (tab === selected) tab.setAttribute("aria-current", "page");
      else tab.removeAttribute("aria-current");
    }
  }
  showExample();
  window.addEventListener("hashchange", showExample);
}
