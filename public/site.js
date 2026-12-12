import "./motion.js";

const time = document.querySelector("#time");
const clock = new Intl.DateTimeFormat("en-GB", {
  timeZone: "Asia/Jakarta", hour: "2-digit", minute: "2-digit",
});

function setTime() {
  time.textContent = clock.format(new Date());
  time.dateTime = time.textContent;
  setTimeout(setTime, 60000 - Date.now() % 60000);
}
setTime();

const bar = document.querySelector(".site-header");
const nav = document.querySelector("#nav");
const menu = document.querySelector("#menu");
const compact = matchMedia("(width < 720px)");
const progress = document.querySelector("#progress");
const percentage = progress.querySelector("span");
const position = document.querySelector("#position");
const links = [...nav.querySelectorAll("a")];
const sections = links.map(link => document.querySelector(link.hash));

function updateMenu(availableHeight) {
  const collapse = compact.matches || availableHeight < 480;
  if (collapse === !menu.hidden) return;
  hideLabel();
  menu.hidden = !collapse;
  nav.classList.toggle("is-menu", collapse);
  if (nav.showPopover) nav.toggleAttribute("popover", collapse);
  else setDisclosure(false);
}

function setDisclosure(open) {
  menu.setAttribute("aria-expanded", String(open));
  nav.hidden = !menu.hidden && !open;
}

function dismissContents() {
  hideLabel();
  if (menu.getAttribute("aria-expanded") !== "true") return;
  if (nav.showPopover) nav.hidePopover();
  else setDisclosure(false);
}

function dismissOutside(event) {
  if (!nav.contains(event.target) && !menu.contains(event.target)) dismissContents();
}

if (nav.showPopover) {
  nav.addEventListener("beforetoggle", event => {
    menu.setAttribute("aria-expanded", String(event.newState === "open"));
  });
} else {
  menu.addEventListener("click", () => setDisclosure(nav.hidden));
}

nav.addEventListener("click", event => {
  if (event.target.closest("a")) dismissContents();
});
document.addEventListener("click", dismissOutside);
document.addEventListener("focusin", dismissOutside);

function hideLabel() {
  nav.querySelector(".show-label")?.classList.remove("show-label");
}

function showLabel(event) {
  hideLabel();
  event.currentTarget.classList.add("show-label");
}

for (const link of links) {
  link.addEventListener("focus", showLabel);
  link.addEventListener("pointerenter", showLabel);
}

document.addEventListener("keydown", event => {
  if (event.key !== "Escape") return;
  if (!nav.showPopover && !menu.hidden && !nav.hidden) {
    setDisclosure(false);
    menu.focus();
  }
  hideLabel();
});

function updatePosition() {
  const length = document.documentElement.scrollHeight - innerHeight;
  const fraction = length > 0 ? Math.max(0, Math.min(1, scrollY / length)) : 1;
  const percent = Math.round(fraction * 100);
  const threshold = bar.offsetHeight + innerHeight * .24;
  const footerTop = sections.at(-1).getBoundingClientRect().top;
  let current = Math.max(0, sections.findLastIndex(section => section.getBoundingClientRect().top <= threshold));
  if (scrollY >= length - 1) {
    const target = links.findIndex(link => link.hash === location.hash);
    const top = sections[target]?.getBoundingClientRect().top;
    current = top >= bar.offsetHeight - 1 ? target : sections.length - 1;
  }
  updateMenu(Math.min(footerTop, innerHeight));
  if (!links[current].hasAttribute("aria-current")) {
    nav.querySelector("[aria-current]")?.removeAttribute("aria-current");
    links[current].setAttribute("aria-current", "location");
  }
  if (percentage.textContent !== `${percent}%` || progress.hidden) {
    progress.hidden = false;
    progress.style.setProperty("--progress", `${percent}%`);
    progress.setAttribute("aria-valuenow", percent);
    percentage.textContent = position.textContent = `${percent}%`;
  }
}

window.addEventListener("scroll", updatePosition, { passive: true });
window.addEventListener("resize", updatePosition);
window.addEventListener("pageshow", updatePosition);
window.addEventListener("hashchange", updatePosition);
new ResizeObserver(updatePosition).observe(document.body);
updatePosition();

document.addEventListener("sound-fx", event => {
  if (event.detail === "cat") progress.classList.add("with-cat");
});

const directory = document.querySelector("#directory");
const search = document.querySelector("#search");
const list = directory.querySelector("ul");
const trigger = document.querySelector("#all-projects");

function projectRow(card) {
  const row = document.createElement("li");
  const link = document.createElement("a");
  link.href = card.querySelector("a").href;
  const name = document.createElement("b");
  name.textContent = card.querySelector("h3").textContent.trim();
  const language = document.createElement("small");
  const [lang, topic] = card.querySelector("small").textContent.split("/");
  language.textContent = lang.trim();
  row.dataset.topics = topic;
  link.append(name, " ", card.querySelector("p").textContent, " ", language);
  row.append(link);
  return row;
}

list.prepend(...[...document.querySelectorAll(".project")].map(projectRow));
const projects = [...list.children].map(item => ({
  item,
  keywords: [item.textContent, item.dataset.topics, item.querySelector("a").pathname].join(" ").toLowerCase(),
}));

function filterProjects() {
  const words = search.value.trim().toLowerCase().split(/\s+/);
  let count = 0;
  for (const { item, keywords } of projects) {
    item.hidden = !words.every(word => keywords.includes(word));
    if (!item.hidden) count++;
  }
  document.querySelector("#matches").textContent = `${count} ${count === 1 ? "project" : "projects"}`;
  document.querySelector("#empty").hidden = count > 0;
  list.parentElement.scrollTop = 0;
}

if (directory.showModal) {
  const button = document.createElement("button");
  button.type = "button";
  button.append(...trigger.childNodes);
  button.id = trigger.id;
  button.className = trigger.className;
  button.setAttribute("aria-haspopup", "dialog");
  trigger.replaceWith(button);
  button.addEventListener("click", () => {
    search.value = "";
    filterProjects();
    directory.showModal();
  });
  search.addEventListener("input", filterProjects);
  search.addEventListener("keydown", event => {
    if (event.isComposing || event.keyCode === 229) return;
    if (event.key === "Escape") {
      event.preventDefault();
      directory.close();
    }
    if (event.key === "Enter") list.querySelector("li:not([hidden]) a")?.click();
  });
  document.querySelector("#close-directory").addEventListener("click", () => directory.close());
  directory.addEventListener("click", event => {
    if (event.target !== directory) return;
    const rect = directory.getBoundingClientRect();
    if (event.clientX < rect.left || event.clientX > rect.right ||
        event.clientY < rect.top || event.clientY > rect.bottom) directory.close();
  });
}
