import { glyphs, keys, plate, screen, tap } from "./hyprstroke-keys.js";
import { createShell } from "./hyprstroke-shell.js";

const byCode = new Map(keys.map(key => [key.code, { ...key, down: false, at: -Infinity }]));
const board = [...byCode.values()];
const byChar = new Map(board.flatMap(key => [...key.chars].map(char => [char, key])));
const twins = { ControlRight: "ControlLeft", AltRight: "AltLeft", MetaRight: "MetaLeft", NumpadEnter: "Enter" };
const modifiers = ["ControlLeft", "MetaLeft", "AltLeft", "ShiftLeft", "ShiftRight"].map(code => byCode.get(code));
const caps = byCode.get("CapsLock");
const demo = ["KeyH", "KeyE", "KeyL", "KeyP", "Enter"].map((code, i) => [1500 + i * 190 + (i > 3) * 260, byCode.get(code)]);
const lifetime = 1200;

function distance(quad, x, y) {
  let inside = true;
  let nearest = Infinity;
  for (let i = 0; i < 8; i += 2) {
    const [ax, ay] = [quad[i], quad[i + 1]];
    const [dx, dy] = [quad[(i + 2) % 8] - ax, quad[(i + 3) % 8] - ay];
    if (dx * (y - ay) < dy * (x - ax)) inside = false;
    const t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)));
    nearest = Math.min(nearest, Math.hypot(x - ax - t * dx, y - ay - t * dy));
  }
  return inside ? 0 : nearest;
}

// The face you point at, else the closest one. The front of a cap belongs to the face above it.
function keyAt(x, y, reach) {
  let best = null;
  let near = reach;
  for (const key of board) {
    const gap = distance(key.quad, x, y) && Math.max(.5, distance(key.quad, x, y - 3));
    if (gap < near) [best, near] = [key, gap];
  }
  return best;
}

function width(label) {
  return [...label].reduce((sum, letter) => sum + glyphs[letter][0] + 1, 7);
}

export function createKeyboard(scene, [atlas, foreleg], { ctx, block, spark, glints }) {
  const canvas = ctx.canvas;
  const field = scene.querySelector(".bench-type");
  const tip = scene.querySelector(".bench-key");
  const status = scene.querySelector('[role="status"]');
  const shell = createShell();
  const script = [...demo];
  let bubbles = ["C", "A", "T", "↵"].map(label => ({ label, at: 0 }));
  let played = 0;
  let capsOn = false;
  let hover = null;
  let aimed = null;
  let aimedAt = 0;
  let touched = 0;
  let named = false;
  let redraw = () => {};
  const physical = new Map();

  function text(line, x, y, color) {
    [...line].forEach((letter, i) => {
      if (letter === " ") return;
      const [w, ...bits] = glyphs[letter] ?? glyphs["?"];
      bits.forEach((row, j) => {
        for (let b = 0; b < w; b++) if (row >> (w - 1 - b) & 1) block(x + 6 * i + b, y + j, 1, 1, color);
      });
    });
  }

  function patch([x, y, w, h, u, v], frame = 0) {
    ctx.drawImage(atlas, u + frame * w, v, w, h, x, y, w, h);
  }

  function overlay(now, moving) {
    const alive = moving ? bubbles.filter(b => b.held || now - b.at < lifetime) : bubbles;
    let x = 202;
    for (const { label, at } of alive.toReversed()) {
      const parts = label.split(" ");
      const lift = moving && now - at < 70 ? 2 : 0;
      for (const part of parts.toReversed()) {
        const w = width(part);
        x -= w;
        if (x < 66) return;
        block(x - 1, 4 + lift, w + 2, 15, "#140f2a");
        block(x, 3 + lift, w, 17, "#140f2a");
        block(x, 6 + lift, w, 13, "#a46575");
        block(x, 4 + lift, w, 12, part === parts.at(-1) && label === alive.at(-1).label ? "#ffb374" : "#fff3cc");
        block(x + 1, 4 + lift, w - 2, 1, "#fff9d8");
        let u = x + 4;
        for (const letter of part) {
          text(letter, u, 7 + lift, "#140f2a");
          u += glyphs[letter][0] + 1;
        }
        if (part !== parts[0]) text("+", x - 8, 7 + lift, "#fff3cc");
        x -= part === parts[0] ? 3 : 11;
      }
    }
  }

  function terminal(time, now, moving) {
    patch(screen);
    if (document.activeElement === field) {
      for (const [x, y, w, h] of [[62, 0, 1, 59], [206, 0, 1, 59], [64, 60, 141, 1]]) block(x, y, w, h, "#ffb570");
    }
    const { rows, caret } = shell.view(field.value, field.selectionStart);
    const top = 6 - rows.length;
    rows.forEach((row, i) => {
      const y = 4 + 9 * (top + i);
      text(row.text, 66, y, row.typed ? "#fff3de" : "#d6c4ea");
      if (row.typed && row.first) text("❯", 66, y, "#85ded1");
    });
    const [x, y] = [66 + 6 * caret.column, 4 + 9 * (top + caret.row)];
    if (!moving || time - touched < 530 || Math.floor((time - touched) / 530) % 2 === 0) {
      block(x, y, 5, 8, "#ffb570");
      text(field.value[field.selectionStart] ?? " ", x, y, "#140f2a");
    }
    if (!field.value && !script.length) text("press any key", x + 9, y, "#94809f");
  }

  function pose(key, now, moving) {
    const age = now - key.at;
    if (key.down || key === aimed) return moving && age < 34 ? 1 : 2;
    if (moving && age < 90) return age < 34 ? 1 : 2;
    if (moving && age < 130) return 1;
    return key === hover ? 3 : 0;
  }

  function capsAndSparks(now, moving) {
    const poses = board.map(key => pose(key, now, moving));
    if (poses.some(Boolean)) {
      patch(plate);
      board.forEach((key, i) => patch(key.sprite, poses[i]));
    }
    if (capsOn) {
      const [, , x, y] = caps.quad;
      block(x - 2, y + 2 + (poses[board.indexOf(caps)] === 2 ? 4 : 0), 2, 2, "#8dffdc");
    }
    if (!moving) return;
    board.forEach((key, i) => {
      const age = now - key.at;
      if (age > 380) return;
      const [x, y] = [(key.quad[0] + key.quad[4]) / 2, (key.quad[1] + key.quad[5]) / 2];
      for (let n = 0; n < 6; n++) {
        const angle = n * 1.047 + i;
        const r = 5 + age / 30;
        spark(x + Math.cos(angle) * r, y - age / 40 + Math.sin(angle) * r * .7, age < 200 ? 1 : 0, "#ffe38a");
      }
    });
  }

  function draw(time, dt, moving) {
    const now = performance.now();
    if (script.length) {
      const box = scene.getBoundingClientRect();
      if (box.top > -box.height * .3 && box.bottom < innerHeight + box.height * .3) played += dt;
      while (script.length && (!moving || played > script[0][0])) {
        type(script[0][1]);
        script.shift();
      }
    }
    if (time < lifetime && script.length === demo.length) bubbles.forEach(b => { b.at = now - time; });
    terminal(time, now, moving);
    overlay(now, moving);
    capsAndSparks(now, moving);
    const slap = now - byCode.get("Enter").at;
    if (moving && slap < 330 && foreleg.naturalWidth) {
      const [x, y, w, h] = tap;
      ctx.drawImage(foreleg, 0, h * (slap < 50 ? 1 : slap < 210 ? 2 : 3), w, h, x, y, w, h);
    }
    const ramp = Math.min(1, time / 1200);
    for (let i = 0; i < 26; i++) {
      const drift = Math.sin(time / 370 + i * .36);
      ctx.globalAlpha = .48 * (1 - i / 26) * ramp;
      block(13 + drift * 3, 87 - i, 2, 1, "#fff0ca");
      block(21 - drift * 2, 86 - i, 1, 1, "#fff0ca");
    }
    ctx.globalAlpha = 1;
    if (ramp === 1 && time % 4300 < 130) {
      for (const x of [235, 253]) {
        block(x, 49, 5, 6, "#f3964a");
        block(x, 52, 5, 1, "#26142b");
        block(x - 1, 51, 1, 1, "#26142b");
        block(x + 5, 51, 1, 1, "#26142b");
      }
    }
    if (ramp === 1) glints(time, [[243, 15], [39, 121], [22, 21], [261, 136]]);
    if (touched === null) touched = time;
  }

  function show(label) {
    const now = performance.now();
    const open = bubbles.at(-1);
    if (open?.held) {
      open.label += ` ${label}`;
      open.at = now;
    } else bubbles = [...bubbles.filter(b => now - b.at < lifetime), { label, at: now }].slice(-8);
    return bubbles.at(-1);
  }

  function strike(key) {
    key.at = performance.now();
    touched = null;
    show(key.label).held = modifiers.some(mod => mod.down);
    if (key === caps) capsOn = !capsOn;
  }

  function letGo() {
    const open = bubbles.at(-1);
    if (!open?.held || modifiers.some(mod => mod.down)) return;
    open.held = false;
    open.at = performance.now();
  }

  function edit(insert, from, to) {
    field.setRangeText(insert, Math.max(0, from), to, "end");
  }

  function set(line) {
    if (line !== null) edit(line, 0, field.value.length);
  }

  function enter() {
    const reply = shell.run(field.value);
    set("");
    // The demo types by itself, so it stays silent, also for screen readers.
    if (script.length) return;
    status.textContent = reply;
    document.dispatchEvent(new CustomEvent("sound-fx", { detail: "select" }));
  }

  function control(letter) {
    if (letter === "c") {
      shell.interrupt(field.value);
      set("");
    }
    if (letter === "l") shell.clear();
  }

  const actions = {
    Enter: enter,
    Tab: () => set(shell.complete(field.value)),
    Escape: () => set(""),
    Backspace: (from, to) => edit("", from === to ? from - 1 : from, to),
    ArrowLeft: from => field.setSelectionRange(Math.max(0, from - 1), Math.max(0, from - 1)),
    ArrowRight: (from, to) => field.setSelectionRange(to + 1, to + 1),
    ArrowUp: () => set(shell.recall(-1, field.value)),
    ArrowDown: () => set(shell.recall(1, field.value)),
  };

  // A drawn key does what the real one would. Shift, Ctrl, Alt and Super wait for the next key.
  function type(key) {
    if (modifiers.includes(key)) {
      key.down = !key.down;
      if (key.down) strike(key);
      else letGo();
      return;
    }
    strike(key);
    const shift = modifiers.some(mod => mod.down && mod.name === "Shift");
    const combo = modifiers.some(mod => mod.down && mod.name !== "Shift");
    const upper = shift !== (capsOn && /[a-z]/.test(key.chars));
    if (byCode.get("ControlLeft").down) control(key.chars[0]);
    else if (key.chars) {
      if (!combo && field.value.length < field.maxLength) edit(key.chars[Number(upper)], field.selectionStart, field.selectionEnd);
    } else actions[key.code]?.(field.selectionStart, field.selectionEnd);
    for (const mod of modifiers) mod.down = false;
    letGo();
  }

  function takeOver() {
    if (script.length) {
      script.length = 0;
      set("");
    }
  }

  function press(key) {
    takeOver();
    type(key);
    redraw();
  }

  function locate(event) {
    const box = canvas.getBoundingClientRect();
    const scale = canvas.width / box.width;
    return keyAt((event.clientX - box.left) * scale, (event.clientY - box.top) * scale, event.pointerType === "mouse" ? 5 : 10);
  }

  function point(key, event) {
    aimed = key;
    tip.hidden = !key;
    if (!key) return;
    tip.textContent = key.name;
    const box = canvas.getBoundingClientRect();
    tip.style.left = `clamp(34px, ${event.clientX - box.left}px, calc(100% - 34px))`;
    tip.style.top = `${event.clientY - box.top - 44}px`;
  }

  canvas.addEventListener("pointerdown", event => {
    const key = locate(event);
    if (event.button || !key) return;
    canvas.setPointerCapture(event.pointerId);
    if (event.pointerType === "mouse") {
      field.focus({ preventScroll: true });
      press(key);
      hover = key;
      aimed = key;
    } else {
      aimedAt = event.timeStamp;
      point(key, event);
    }
    redraw();
  });
  canvas.addEventListener("pointermove", event => {
    if (event.pointerType === "mouse") {
      const key = locate(event);
      canvas.style.cursor = key ? "pointer" : "";
      if (key === hover) return;
      hover = key;
    } else if (aimed) point(locate(event), event);
    redraw();
  });
  canvas.addEventListener("pointerup", event => {
    const key = aimed;
    point(null);
    if (key && event.pointerType !== "mouse") press(key);
    redraw();
  });
  for (const name of ["pointercancel", "pointerleave"]) {
    canvas.addEventListener(name, () => {
      hover = null;
      point(null);
      redraw();
    });
  }
  // A quick swipe scrolls the page; a finger that rests first slides from key to key.
  canvas.addEventListener("touchmove", event => {
    if (aimed && event.timeStamp - aimedAt > 140 && event.cancelable) event.preventDefault();
  }, { passive: false });
  // Keep the focus where it is. After a tap it would open the phone's own keyboard.
  canvas.addEventListener("mousedown", event => event.preventDefault());

  function find(event) {
    return byChar.get(event.key) ?? byCode.get(twins[event.code] ?? event.code) ?? byCode.get(event.key);
  }

  field.addEventListener("keydown", event => {
    if (event.isComposing || event.keyCode === 229) return;
    takeOver();
    const key = find(event);
    named = Boolean(key);
    if (key && !event.repeat) {
      physical.set(event.code, key);
      key.down = true;
      strike(key);
      capsOn = event.getModifierState("CapsLock") !== (key === caps);
    }
    if (event.key === "Escape") field.blur();
    else if (event.ctrlKey && !event.altKey && !event.metaKey) {
      if (field.selectionStart === field.selectionEnd) control(event.key.toLowerCase());
    } else if (!event.altKey && !event.metaKey && ["Enter", "ArrowUp", "ArrowDown"].includes(event.key)) {
      event.preventDefault();
      actions[event.key]();
    }
    redraw();
  });
  field.addEventListener("keyup", event => {
    const key = physical.get(event.code);
    if (key) key.down = false;
    physical.delete(event.code);
    letGo();
    redraw();
  });
  // Screen keyboards send text without naming the key.
  field.addEventListener("input", event => {
    takeOver();
    if (!named) for (const char of event.data ?? "") if (byChar.has(char)) strike(byChar.get(char));
    named = false;
    redraw();
  });
  field.addEventListener("focus", () => redraw());
  field.addEventListener("blur", () => {
    for (const key of physical.values()) key.down = false;
    physical.clear();
    letGo();
    redraw();
  });
  document.addEventListener("selectionchange", () => {
    if (document.activeElement === field) redraw();
  });

  return {
    draw,
    field,
    start(refresh) {
      redraw = refresh;
    },
  };
}
