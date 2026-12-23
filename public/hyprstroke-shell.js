export const columns = 23;
export const rows = 6;

const answers = {
  help: "ls cat whoami clear\nhyprstroke sudo vim",
  ls: "hyprstroke/  lab-ops/\npapercuts/  todo.txt",
  cat: " /\\_/\\\n( o.o )\n > ^ <",
  whoami: "fazuh\nI write Rust tools and\nrun a homelab.",
  hyprstroke: "Already on. Look up.",
  sudo: "You are not in the\nsudoers file. The cat\nhas been told.",
  vim: "I would never get out.",
};
const names = [...Object.keys(answers), "clear"];

function read(file) {
  if (file === "todo.txt") return "1. feed the cat\n2. buy more keycaps";
  if (/^(hyprstroke|lab-ops|papercuts)\/?$/.test(file)) return "cat: that is a folder";
  return `cat: no ${file} here`;
}

function answer(line) {
  const [name, file] = line.trim().split(/\s+/);
  const command = name.toLowerCase();
  if (command === "cat" && file) return read(file);
  return Object.hasOwn(answers, command) ? answers[command] : `sh: ${name}: not found`;
}

function wrap({ text, typed }) {
  const lines = [];
  for (let i = 0; i < text.length || !i; i += columns) lines.push({ text: text.slice(i, i + columns), typed, first: !i });
  return lines;
}

export function createShell() {
  let log = [];
  const history = [];
  let at = 0;
  let draft = "";

  function print(text, typed = false) {
    for (const line of text.split("\n")) log.push({ text: line, typed });
    log = log.slice(-rows);
  }
  print("❯ cat", true);
  print(answers.cat);

  return {
    run(line) {
      const command = line.trim();
      if (command && history.at(-1) !== command) history.push(command);
      at = history.length;
      print(`❯ ${line}`, true);
      if (command.toLowerCase() === "clear") log = [];
      if (!command || !log.length) return "";
      const said = answer(command);
      print(said);
      return said;
    },
    interrupt(line) {
      print(`❯ ${line}^C`, true);
      at = history.length;
    },
    clear() {
      log = [];
    },
    recall(step, line) {
      if (at + step < 0 || at + step > history.length) return null;
      if (at === history.length) draft = line;
      at += step;
      return history[at] ?? draft;
    },
    complete: line => (line && names.find(name => name.startsWith(line.toLowerCase()))) || line,
    // The last rows that fit, and the cell of the caret. Rows without a caret scroll away first.
    view(line, caret) {
      const input = wrap({ text: `❯ ${line}`, typed: true });
      const cell = caret + 2;
      if (cell === input.length * columns) input.push({ text: "", typed: true });
      const before = log.flatMap(wrap);
      const row = before.length + Math.floor(cell / columns);
      const top = Math.min(row, Math.max(0, before.length + input.length - rows));
      return { rows: [...before, ...input].slice(top, top + rows), caret: { row: row - top, column: cell % columns } };
    },
  };
}
