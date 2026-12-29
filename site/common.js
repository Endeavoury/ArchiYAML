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
if (library?.closest(".browse")) {
  const search = library.querySelector("input");
  const groups = [...library.querySelectorAll("details")];
  const expanded = new Set();
  search.closest("label").hidden = false;

  const browse = library.closest(".browse");
  const shelves = library.querySelector(".shelves");
  const narrow = window.matchMedia?.("(max-width: 760px)");
  function openTopic() {
    const linked = groups.find((group) => "#" + group.id === location.hash);
    if (linked) {
      browse.open = true;
      linked.open = true;
      shelves.scrollTop = linked.offsetTop;
    }
  }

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
    if (query) shelves.scrollTop = 0;
    for (const section of library.querySelectorAll("section"))
      section.hidden = !section.querySelector("details:not([hidden])");
    library.querySelector('[role="status"]').textContent = count
      ? count + (count === 1 ? " document" : " documents")
      : "No results. Try a different topic, title or path.";
  }
  search.addEventListener("input", filter);
  filter();
  function reveal() {
    const active = shelves.querySelector('[aria-current="page"]');
    const topic = active.closest("details");
    topic.open = true;
    // Scroll only the sidebar, leaving article anchors in place.
    const top = active.offsetTop;
    if (
      top < shelves.scrollTop ||
      top + active.offsetHeight > shelves.scrollTop + shelves.clientHeight
    )
      shelves.scrollTop = Math.max(
        0,
        topic.offsetTop - 48,
        top - shelves.clientHeight / 2,
      );
  }
  function resizeMenu() {
    browse.open = !narrow?.matches;
    if (browse.open && !search.value) reveal();
  }
  resizeMenu();
  openTopic();
  window.addEventListener("hashchange", openTopic);
  narrow?.addEventListener("change", resizeMenu);
  browse.addEventListener("toggle", () => {
    if (browse.open && !search.value) {
      reveal();
      openTopic();
    }
  });
  browse.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && narrow?.matches && !search.value) {
      browse.open = false;
      browse.querySelector("summary").focus();
    }
  });

  // Keep the search and tree mounted while replacing the article. Without
  // fetch, each link still opens a fully rendered, independently usable reader.
  if (window.fetch && location.protocol.startsWith("http")) {
    const reader = library.closest(".reader");
    const pages = new Map(
      [...shelves.querySelectorAll("a")].map((link) => [link.href, link]),
    );
    const indexUrl = library.querySelector(".parents a").href;
    let currentPath = location.pathname;
    let pending = 0;
    // Header, footer and tree must keep their original URLs across folder depths.
    for (const node of document.querySelectorAll("[href], [src]")) {
      if (node.closest(".reading")) continue;
      const attr = node.hasAttribute("href") ? "href" : "src";
      const value = node.getAttribute(attr);
      if (!value.startsWith("#"))
        node.setAttribute(attr, new window.URL(value, location.href).href);
    }

    async function read(url, push) {
      const request = ++pending;
      try {
        const response = await window.fetch(url);
        if (!response.ok) throw Error("Missing document");
        const template = document.createElement("template");
        template.innerHTML = await response.text();
        if (request !== pending) return;
        const next = template.content.querySelector(".reading");
        const parents = template.content.querySelector(".parents");
        const current = template.content.querySelector(
          ".catalog [aria-current]",
        );
        if (!current) throw Error("Missing current document");
        const active = pages.get(
          new window.URL(current.getAttribute("href"), url).href,
        );
        if (!next || !parents || !active) throw Error("Invalid document");
        if (push) window.history.pushState(null, "", url);
        currentPath = url.pathname;
        document.title = template.content.querySelector("title").textContent;
        for (const meta of template.content.querySelectorAll(
          'link[rel="canonical"], meta[name="description"], meta[property^="og:"]',
        )) {
          const key = meta.hasAttribute("property")
            ? "property"
            : meta.hasAttribute("rel")
              ? "rel"
              : "name";
          document.head
            .querySelector(`[${key}="${meta.getAttribute(key)}"]`)
            ?.replaceWith(meta);
        }
        reader.querySelector(".reading").replaceWith(next);
        library.querySelector(".parents").replaceWith(parents);
        shelves.querySelector("[aria-current]").removeAttribute("aria-current");
        active.setAttribute("aria-current", "page");
        // Preserve the index topic fragments without colliding with Markdown IDs.
        const index = template.content.querySelector(".library details[id]");
        document
          .querySelector("#navigation [aria-current]")
          .setAttribute("aria-current", index ? "page" : "location");
        for (const group of groups) {
          if (index) group.id = group.dataset.topic;
          else group.removeAttribute("id");
        }
        search.value = "";
        filter();
        reveal();
        if (narrow?.matches) browse.open = false;
        next.focus({ preventScroll: true });
        const target = document.getElementById(
          decodeURIComponent(url.hash.slice(1)),
        );
        if (target && shelves.contains(target)) openTopic();
        else if (target) target.scrollIntoView();
        else window.scrollTo(0, 0);
      } catch {
        if (request === pending) location.assign(url.href);
      }
    }
    reader.addEventListener("click", (event) => {
      const link = event.target.closest("a");
      if (
        !link ||
        link.target ||
        link.hasAttribute("download") ||
        event.defaultPrevented ||
        event.button !== 0 ||
        event.ctrlKey ||
        event.metaKey ||
        event.altKey ||
        event.shiftKey
      )
        return;
      const url = new window.URL(link.href);
      const file = new window.URL(url);
      file.hash = "";
      if (link.matches(".doc-meta a:first-child")) {
        event.preventDefault();
        search.value = "";
        filter();
        browse.open = true;
        reveal();
        shelves.querySelector("[aria-current]").focus();
        return;
      }
      if (
        (!pages.has(file.href) && file.href !== indexUrl) ||
        (url.pathname === location.pathname && url.hash)
      )
        return;
      event.preventDefault();
      read(url, true);
    });
    window.addEventListener("popstate", () => {
      pending++;
      if (currentPath !== location.pathname)
        read(new window.URL(location.href), false);
    });
  }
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

const archive = document.querySelector(".release-history");
if (archive) {
  const filter = archive.querySelector("input");
  const versions = [...archive.querySelectorAll(".release-row")];
  const count = archive.querySelector('[role="status"]');
  filter.parentElement.hidden = false;
  filter.addEventListener("input", () => {
    const term = filter.value.trim().toLowerCase();
    let matches = 0;
    for (const row of versions) {
      row.hidden = !(row.textContent + " " + row.dataset.notes)
        .toLowerCase()
        .includes(term);
      if (!row.hidden) matches++;
    }
    count.textContent = matches
      ? matches + (matches === 1 ? " version" : " versions")
      : "No matching versions. Try a different version or keyword.";
  });
}
