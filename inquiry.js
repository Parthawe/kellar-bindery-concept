const parts = {
  cover: {
    title: "Photograph the cover",
    note: "Photograph the whole cover and the area that concerns you. Note the book’s size and what you’d like to preserve.",
    prompt: "What I’m noticing about the cover:",
  },
  spine: {
    title: "Show the spine and hinges",
    note: "Photograph the spine and where it meets the covers. Include a side view if it shows the issue. Mention anything that is loose or detached.",
    prompt: "What I’m noticing about the spine or hinges:",
  },
  pages: {
    title: "Show the page edges",
    note: "Photograph the page edges and any loose sheets you can see easily. Note whether an issue affects one page, several pages, or the whole book.",
    prompt: "What I’m noticing about the pages:",
  },
};

const choices = document.querySelector(".choices");
const title = document.querySelector("#note-title");
const note = document.querySelector("#note");
const email = document.querySelector("#start-email");
const marker = document.querySelector("#part-marker");
const model = document.querySelector("#model");
const status = model.querySelector(".model-status");
const canvas = model.querySelector("canvas");
const turn = model.querySelector(".turn");
let selected = "cover";
let viewer;
let requested = false;

function choose(part) {
  selected = part;
  const entry = parts[part];
  title.textContent = entry.title;
  note.textContent = entry.note;
  marker.dataset.part = part;
  for (const button of choices.querySelectorAll("button")) {
    button.setAttribute("aria-pressed", String(button.dataset.part === part));
  }
  const message = [
    "Hello,",
    "",
    "I’d like to ask about a book I have.",
    "",
    "Book title or description:",
    "Approximate size:",
    entry.prompt,
    "What I’d like to preserve:",
    "",
    "Would you be able to discuss an examination or estimate?",
    "",
    "Thank you,",
  ].join("\r\n");
  email.href = "mailto:skkellar@sbcglobal.net?subject=" + encodeURIComponent("Book conservation inquiry") + "&body=" + encodeURIComponent(message);
  viewer?.highlight(part);
}

choices.hidden = marker.hidden = model.hidden = false;
choose(selected);
choices.addEventListener("click", event => {
  const button = event.target.closest("[data-part]");
  if (button) choose(button.dataset.part);
});

model.addEventListener("toggle", async () => {
  viewer?.resize();
  if (!model.open || requested) return;
  requested = true;
  status.textContent = "Loading book…";
  try {
    const { mountBook } = await import("./assets/viewer.js");
    canvas.hidden = false;
    viewer = await mountBook(canvas, new URL("./assets/book.glb", import.meta.url));
    viewer.highlight(selected);
    turn.hidden = false;
    status.textContent = "Choose an area above to highlight it on the book.";
  } catch {
    canvas.hidden = true;
    status.textContent = "The 3D view didn’t load. You can still use the illustration and photo checklist.";
  }
});

turn.addEventListener("click", event => {
  const button = event.target.closest("[data-turn]");
  if (button) viewer.rotate(Number(button.dataset.turn));
});
