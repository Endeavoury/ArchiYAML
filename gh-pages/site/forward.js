// When Pages serves master, keep public section URLs and their deep links.
const page = new URL(document.querySelector("a").href);
page.search = location.search;
page.hash = location.hash;
location.replace(page.href);
