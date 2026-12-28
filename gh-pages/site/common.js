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
  const groups = [...library.querySelectorAll("details")];
  const expanded = new Set();
  search.closest("label").hidden = false;

  function openTopic() {
    const linked = groups.find((group) => "#" + group.id === location.hash);
    if (linked) linked.open = true;
  }
  openTopic();
  window.addEventListener("hashchange", openTopic);

  function filter() {
    const query = search.value.toLowerCase().trim();
    const terms = query.split(/\s+/);
    const searching = library.classList.contains("searching");
    library.classList.toggle("searching", !!query);
    if (query && !searching) {
      expanded.clear();
      for (const group of groups) if (group.open) expanded.add(group);
    }
    let count = 0;
    for (const group of groups) {
      const topic = group.querySelector("summary span").textContent;
      const section = group.closest("section").querySelector("h2").textContent;
      let matches = 0;
      for (const link of group.querySelectorAll(".catalog a")) {
        const text = [section, topic, link.textContent].join(" ").toLowerCase();
        link.hidden = !terms.every((term) => text.includes(term));
        if (!link.hidden) matches++;
      }
      count += matches;
      group.querySelector("summary small").textContent = matches;
      group.hidden = !matches;
      if (query) group.open = !!matches;
      else if (searching) group.open = expanded.has(group);
    }
    for (const section of library.querySelectorAll("section"))
      section.hidden = !section.querySelector("details:not([hidden])");
    library.querySelector('[role="status"]').textContent = count
      ? count + (count === 1 ? " document" : " documents")
      : "No results. Try a different topic, title or path.";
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
