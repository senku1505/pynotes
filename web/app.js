// The same files as the "pyodide" npm package at this version.
const PYODIDE = "https://cdn.jsdelivr.net/npm/pyodide@314.0.8/";
// pynotes and what it needs, pinned so a new release can't break the demo.
// typer stays at 0.25 because later versions need pydantic, which is a large download.
const WHEELS = [
  "https://files.pythonhosted.org/packages/8d/f5/f3e188137dc3316fff1cc9ffe1a0bc4a3de7093266094e4b86c25ce93415/pynotes_cli-0.2.0-py3-none-any.whl",
  "https://files.pythonhosted.org/packages/9a/72/193d4e586ec5a4db834a36bbeb47641a62f951f114ffd0fe5b1b46e8d56f/typer-0.25.0-py3-none-any.whl",
  "https://files.pythonhosted.org/packages/31/7d/164b7ffc8624fe9efb4221bf9af485d5c1e41b9ae118045d2b6dc5457d8b/click-8.5.1-py3-none-any.whl",
  "https://files.pythonhosted.org/packages/82/3b/64d4899d73f91ba49a8c18a8ff3f0ea8f1c1d75481760df8c68ef5235bf5/rich-15.0.0-py3-none-any.whl",
  "https://files.pythonhosted.org/packages/1e/69/7571ad1e4f4bc84a53d917d18e4cf0b75c2c71b2ee5baeb44637a91c47f6/pygments-2.21.1-py3-none-any.whl",
  "https://files.pythonhosted.org/packages/18/9e/fe8e0e95757f448e97099819bdfcd0efeea28b85abb4944c13fa9165fe16/markdown_it_py-4.4.0-py3-none-any.whl",
  "https://files.pythonhosted.org/packages/b3/38/89ba8ad64ae25be8de66a6d463314cf1eb366222074cfda9ee839c56a4b4/mdurl-0.1.2-py3-none-any.whl",
  "https://files.pythonhosted.org/packages/e0/f9/0595336914c5619e5f28a1fb793285925a8cd4b432c9da0a987836c7f822/shellingham-1.5.4-py2.py3-none-any.whl",
  "https://files.pythonhosted.org/packages/5e/b1/9530d6bee606979d54501adcc767d958a38929827f11a524b0d93429d2ad/annotated_doc-0.0.7-py3-none-any.whl",
];

const screen = document.querySelector("#screen");
const log = document.querySelector("#log");
const form = document.querySelector("#entry");
const label = document.querySelector("#entry-label");
const line = document.querySelector("#line");
const area = document.querySelector("#area");
const actions = document.querySelector("#actions");
const save = document.querySelector("#save");
const suggestions = document.querySelector("#suggestions");

const touch = matchMedia("(pointer: coarse)").matches;
const history = [];
let historyIndex = 0;
let runPython;
let session = null; // the command waiting for an answer
let field = line;

// Output

const COLORS = ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"];

function paletteColor(n) {
  if (n < 16) return `var(--${COLORS[n % 8]})`;
  if (n > 231) return `rgb(${Array(3).fill(8 + (n - 232) * 10)})`;
  const level = (v) => (v ? 55 + v * 40 : 0);
  n -= 16;
  return `rgb(${[Math.floor(n / 36), Math.floor(n / 6) % 6, n % 6].map(level)})`;
}

function applyCodes(style, text) {
  const codes = text.split(";").map(Number);
  for (let i = 0; i < codes.length; i++) {
    const code = codes[i];
    if (code === 0) for (const key in style) delete style[key];
    else if (code === 1) style.fontWeight = "700";
    else if (code === 2) style.opacity = "0.72";
    else if (code === 3) style.fontStyle = "italic";
    else if (code === 4) style.textDecoration = "underline";
    else if (code === 9) style.textDecoration = "line-through";
    else if (code === 22) { delete style.fontWeight; delete style.opacity; }
    else if (code === 23) delete style.fontStyle;
    else if (code === 24 || code === 29) delete style.textDecoration;
    else if (code === 39) delete style.color;
    else if (code === 49) delete style.backgroundColor;
    else if (code === 38 || code === 48) {
      const key = code === 38 ? "color" : "backgroundColor";
      if (codes[i + 1] === 5) { style[key] = paletteColor(codes[i + 2]); i += 2; }
      else if (codes[i + 1] === 2) { style[key] = `rgb(${codes.slice(i + 2, i + 5)})`; i += 4; }
    }
    else if (code >= 30 && code <= 37) style.color = paletteColor(code - 30);
    else if (code >= 90 && code <= 97) style.color = paletteColor(code - 90);
    else if (code >= 40 && code <= 47) style.backgroundColor = paletteColor(code - 40);
  }
}

// Turns terminal escape codes into styled elements. Text is only ever set as
// text, never as HTML.
function print(text) {
  if (!text) return;
  const block = document.createElement("pre");
  const escapes = /\x1b\[([\d;]*)([A-Za-z])|\x1b\]8;[^;]*;(.*?)(?:\x1b\\|\x07)/g;
  const style = {};
  let link = "";
  let end = 0;
  const add = (part) => {
    if (!part) return;
    const node = document.createElement(link ? "a" : "span");
    if (link) Object.assign(node, { href: link, target: "_blank", rel: "noopener noreferrer" });
    Object.assign(node.style, style);
    node.textContent = part;
    block.append(node);
  };
  for (const match of text.matchAll(escapes)) {
    add(text.slice(end, match.index));
    end = match.index + match[0].length;
    if (match[2] === "m") applyCodes(style, match[1]);
    else if (match[3] !== undefined) link = /^https?:/i.test(match[3]) ? match[3] : "";
  }
  add(text.slice(end));
  log.append(block);
}

function printEntry(mark, text, className) {
  const block = document.createElement("pre");
  block.className = className;
  block.dataset.mark = mark;
  block.textContent = text;
  log.append(block);
}

function columns() {
  const probe = document.createElement("pre");
  probe.className = "probe";
  probe.textContent = "0".repeat(100);
  log.append(probe);
  const width = probe.getBoundingClientRect().width / 100;
  probe.remove();
  return Math.max(24, Math.min(100, Math.floor(log.clientWidth / width)));
}

// Input

function showEntry(prompt) {
  const multiline = prompt?.kind === "multiline";
  field = multiline ? area : line;
  line.hidden = multiline;
  area.hidden = !multiline;
  actions.hidden = !prompt;
  suggestions.hidden = Boolean(prompt);
  save.textContent = multiline ? "Save note" : "Next";
  if (prompt?.kind === "confirm") save.textContent = "Answer";
  form.dataset.mark = prompt ? "?" : "$";
  label.textContent = prompt ? prompt.message : "Command";
  label.className = prompt ? "" : "visually-hidden";
  line.placeholder = prompt ? "" : "Type a command";
  field.value = prompt?.default ?? "";
  form.hidden = false;
  resize();
  if (!touch || prompt) field.focus({ preventScroll: true });
  field.setSelectionRange(field.value.length, field.value.length);
  screen.scrollTop = screen.scrollHeight;
}

function resize() {
  area.style.height = "auto";
  area.style.height = `${area.scrollHeight}px`;
}

function step() {
  const result = JSON.parse(
    runPython(session.command, JSON.stringify(session.answers), session.columns),
  );
  // The command starts over for each answer, so skip what was already shown.
  print(result.output.slice(session.shown));
  session.shown = result.output.length;
  session.prompt = result.prompt;
  if (!result.prompt) session = null;
  showEntry(result.prompt);
}

function start(command) {
  command = command.trim();
  printEntry("$", command, "command");
  if (!command) return showEntry();
  if (history.at(-1) !== command) history.push(command);
  historyIndex = history.length;
  if (command === "clear") {
    log.replaceChildren();
    return showEntry();
  }
  session = { command, answers: [], shown: 0, columns: columns() };
  step();
}

function answer(value) {
  const { prompt } = session;
  const separator = prompt.kind === "multiline" ? "\n" : " ";
  printEntry("?", prompt.message + separator + (value ?? "^C"), "answer");
  session.answers.push(value);
  step();
}

function submit() {
  if (session) answer(field.value);
  else start(field.value);
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  submit();
});

document.querySelector("#cancel").addEventListener("click", () => answer(null));

form.addEventListener("keydown", (event) => {
  if (event.isComposing || (event.target !== line && event.target !== area)) return;
  const selected = field.selectionStart !== field.selectionEnd;
  if (event.ctrlKey && event.key === "c" && !selected) {
    event.preventDefault();
    if (session) answer(null);
    else {
      printEntry("$", `${line.value}^C`, "command");
      showEntry();
    }
  } else if (event.ctrlKey && event.key === "l" && !session) {
    event.preventDefault();
    log.replaceChildren();
  } else if (field === area && event.key === "Enter" && (event.altKey || event.ctrlKey || event.metaKey)) {
    event.preventDefault();
    submit();
  } else if (!session && (event.key === "ArrowUp" || event.key === "ArrowDown")) {
    event.preventDefault();
    historyIndex += event.key === "ArrowUp" ? -1 : 1;
    historyIndex = Math.max(0, Math.min(history.length, historyIndex));
    line.value = history[historyIndex] ?? "";
  }
});

area.addEventListener("input", resize);

// Clicking anywhere on the page types, unless the click was selecting text.
screen.addEventListener("click", (event) => {
  if (touch || form.hidden || event.target.closest("a, button, input, textarea")) return;
  if (getSelection().isCollapsed) field.focus({ preventScroll: true });
});

suggestions.addEventListener("click", (event) => {
  const button = event.target.closest("button");
  if (button) start(button.textContent);
});

const copy = document.querySelector("#copy");
copy.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText("pip install pynotes-cli");
    copy.textContent = "Copied";
  } catch {
    copy.textContent = "Select the text to copy it";
  }
  setTimeout(() => (copy.textContent = "Copy"), 2000);
});

// Start

async function boot() {
  const status = document.querySelector("#status");
  try {
    const source = fetch("demo.py").then((response) => {
      if (!response.ok) throw new Error(`demo.py: ${response.status}`);
      return response.text();
    });
    const { loadPyodide } = await import(`${PYODIDE}pyodide.mjs`);
    const pyodide = await loadPyodide({ indexURL: PYODIDE });
    status.textContent = "Installing pynotes…";
    await pyodide.loadPackage(WHEELS, { messageCallback: () => {} });
    pyodide.runPython(await source);
    runPython = pyodide.globals.get("run");
    status.remove();
    start("pynotes list");
  } catch (error) {
    console.error(error);
    status.textContent =
      "The demo could not start. Check your connection and reload the page, or install pynotes with the command above.";
    status.classList.add("failed");
  }
}

boot();
