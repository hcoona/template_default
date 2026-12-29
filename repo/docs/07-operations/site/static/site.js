"use strict";

const root = new URL(".", document.currentScript.src);
const language = document.documentElement.lang.split("-")[0];
const zh = language === "zh";
const one = selector => document.querySelector(selector);
const all = selector => document.querySelectorAll(selector);

const alternate = one(".language");
const shared = new Set(alternate.dataset.shared.split(" "));
function matchSection() {
  let id;
  try { id = decodeURIComponent(location.hash.slice(1)); } catch {}
  alternate.hash = shared.has(id) ? location.hash : "";
}
window.addEventListener("hashchange", matchSection);
matchSection();

one("#theme").onclick = () => {
  const settings = document.documentElement.dataset;
  settings.theme = settings.theme === "dark" ? "light" : "dark";
  try { localStorage.setItem("docs-theme", settings.theme); } catch {}
};

// Filter existing links so the entire library also works without JavaScript.
const scope = one(".scope select");
if (scope) {
  scope.onchange = () => {
    let total = 0;
    for (const group of all(".groups details")) {
      let count = 0;
      for (const link of group.querySelectorAll("a")) {
        link.hidden = Boolean(scope.value && scope.value !== link.dataset.owner);
        if (!link.hidden) count++;
      }
      group.querySelector(".count").textContent = count;
      group.hidden = !count;
      total += count;
    }
    one("#total").textContent = total;
  };
  scope.onchange();
}

const toggle = one("#toggle");
function setMenu(open) {
  document.body.classList.toggle("menu-open", open);
  toggle?.setAttribute("aria-expanded", String(open));
  if (open) one("#sidebar [aria-current]")?.scrollIntoView({ block: "nearest" });
}
if (toggle) {
  toggle.onclick = () => setMenu(!document.body.classList.contains("menu-open"));
  document.addEventListener("click", event => {
    if (!event.target.closest("#sidebar, #toggle")) setMenu(false);
  });
  const current = one("#sidebar [aria-current]");
  if (current) one("#sidebar").scrollTop = current.offsetTop - 150;
  const sections = [...all(".outline nav a")].map(link => ({
    link, heading: document.getElementById(decodeURIComponent(link.hash.slice(1)))
  })).filter(item => item.heading);
  function trackHeading() {
    const active = sections.findLast(item => item.heading.getBoundingClientRect().top <= 130);
    for (const item of sections) item.link.classList.toggle("active", item === active);
  }
  window.addEventListener("scroll", trackHeading, { passive: true });
  trackHeading();
}

for (const block of all(".highlight")) {
  const code = block.querySelector("pre code");
  if (!code || !navigator.clipboard) continue;
  const button = document.createElement("button");
  button.className = "copy";
  const label = zh ? "复制" : "Copy";
  button.textContent = label;
  button.onclick = async () => {
    try {
      await navigator.clipboard.writeText(code.textContent);
      button.textContent = zh ? "已复制" : "Copied";
    } catch {
      button.textContent = zh ? "请手动复制" : "Copy manually";
    }
    setTimeout(() => { button.textContent = label; }, 1800);
  };
  block.append(button);
}

// Load the portable index only on demand. Never inject document text as HTML.
const dialog = one("#search");
const input = dialog.querySelector("input");
const statusLine = one("#search-status");
const results = one("#results");
let loading = false;
let selected = 0;

function openSearch() {
  setMenu(false);
  dialog.showModal();
  input.focus();
  input.select();
  if (window.docsIndex) return search();
  if (loading) return;
  loading = true;
  statusLine.textContent = zh ? "正在加载索引…" : "Loading index…";
  const script = document.createElement("script");
  script.src = new URL("search-index.js", root);
  script.onload = search;
  script.onerror = () => {
    loading = false;
    statusLine.textContent = zh ? "无法加载搜索索引，请重新构建网站。" : "Index unavailable. Rebuild the site.";
  };
  document.head.append(script);
}

function selectResult(index) {
  results.children[selected]?.classList.remove("selected");
  selected = index;
  const link = results.children[index];
  link?.classList.add("selected");
  link?.scrollIntoView({ block: "nearest" });
}

function search() {
  if (!window.docsIndex) return;
  const query = input.value.trim().toLowerCase();
  results.replaceChildren();
  if (!query) {
    statusLine.textContent = zh ? "搜索中英文全文，试试「原始输入」或「SITE-001」。" : "Search both languages. Try “original input” or “SITE-001”.";
    return;
  }
  const words = query.split(/\s+/);
  const matches = [];
  for (const doc of window.docsIndex) {
    const title = doc.title.toLowerCase();
    const text = doc.text.toLowerCase();
    if (!words.every(word => text.includes(word) || title.includes(word))) continue;
    const id = doc.ids?.includes(query) ? query : "";
    const score = (doc.lang === language ? 100 : 0) + (title === query ? 60 : 0) +
      (id ? 40 : 0) + (title.includes(query) ? 30 : 0) + (text.includes(query) ? 10 : 0);
    matches.push({ doc, id, score, start: Math.max(0, text.indexOf(words[0])) });
  }
  matches.sort((a, b) => b.score - a.score || a.start - b.start);
  statusLine.textContent = matches.length
    ? (zh ? "找到 " + matches.length + " 篇文档" : "Results · " + matches.length)
    : (zh ? "没有找到相关文档，试试其他关键词。" : "No results. Try other keywords.");
  for (const { doc, id, start } of matches) {
    const link = document.createElement("a");
    link.href = new URL(doc.url, root) + (id ? "#" + encodeURIComponent(id) : "");
    link.onclick = () => dialog.close();
    const title = document.createElement("strong");
    title.textContent = doc.title;
    const meta = document.createElement("small");
    meta.textContent = doc.owner + " · " + (doc.lang === "zh" ? "中文" : "EN");
    const snippet = document.createElement("p");
    const mark = document.createElement("mark");
    const end = start + words[0].length;
    mark.textContent = doc.text.slice(start, end);
    snippet.append((start > 24 ? "…" : "") + doc.text.slice(Math.max(0, start - 24), start),
      mark, doc.text.slice(end, end + 68), doc.text.length > end + 68 ? "…" : "");
    link.append(title, meta, snippet);
    results.append(link);
  }
  results.scrollTop = 0;
  selectResult(0);
}

for (const button of all("[data-search]")) button.onclick = openSearch;
input.oninput = search;
dialog.querySelector("button").onclick = () => dialog.close();
dialog.onclick = event => {
  if (event.target === dialog) dialog.close();
};
document.addEventListener("keydown", event => {
  if (event.isComposing) return;
  if (((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") ||
      (event.key === "/" && !dialog.open)) {
    event.preventDefault();
    openSearch();
  } else if (event.key === "Escape") {
    if (dialog.open) {
      event.preventDefault();
      dialog.close();
    }
    setMenu(false);
  } else if (event.target === input && results.children.length) {
    if (event.key === "Enter") results.children[selected].click();
    if (["ArrowDown", "ArrowUp"].includes(event.key)) {
      event.preventDefault();
      const n = results.children.length;
      selectResult((selected + (event.key === "ArrowDown" ? 1 : -1) + n) % n);
    }
  }
});
