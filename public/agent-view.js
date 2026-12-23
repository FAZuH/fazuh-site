import { animate } from "./motion.js";
import { clamp, createPen, ease, hash } from "./agent-kit.js";

const shapes = { wide: [540, 260], tall: [188, 264] };
const still = 4000;
const cell = 8;

export function createView(dialog, sheets, world) {
  const stage = dialog.querySelector(".agents-view-stage");
  const canvas = stage.querySelector("canvas");
  const title = dialog.querySelector("h3");
  const list = dialog.querySelector(".agents-view-steps");
  const note = dialog.querySelector(".agents-view-note");
  const act = dialog.querySelector(".agents-view-act");
  const hold = dialog.querySelector(".agents-view-hold");
  const pen = createPen(canvas.getContext("2d"), sheets);
  const { ctx } = pen;
  let scene;
  let machine;
  let opener;
  let shot;
  let step = 0;
  let age = 0;
  let clock = 0;
  let unit = 2;
  let fitted;
  let paused = false;
  let dive = null;
  let leave;

  const lively = () => document.documentElement.dataset.motion === "on";
  const redraw = animate(canvas, draw);

  function fit() {
    const { clientWidth, clientHeight } = stage;
    const size = `${clientWidth} ${clientHeight}`;
    if (!scene || !clientWidth || !clientHeight || size === fitted) return;
    fitted = size;
    const room = ([width, height]) => Math.min(clientWidth / width, clientHeight / height);
    const shape = room(shapes.wide) >= Math.min(1.5, room(shapes.tall)) ? "wide" : "tall";
    const scale = room(shapes[shape]);
    unit = scale < 2 ? Math.max(1, Math.floor(scale * 4) / 4) : Math.min(3, Math.floor(scale));
    canvas.width = Math.ceil(clientWidth / unit);
    canvas.height = Math.ceil(clientHeight / unit);
    canvas.style.width = `${canvas.width * unit}px`;
    const [width, height] = shapes[shape];
    scene.layout(shape, canvas.width, canvas.height, (canvas.width - width) >> 1, (canvas.height - height) >> 1);
    draw(0, 0, lively());
  }

  function go(index, words = scene.steps[index].note, byHand = true) {
    step = index;
    age = 0;
    // A visitor who picks a step hears its caption. Steps that pass by themselves stay quiet.
    note.setAttribute("aria-live", byHand ? "polite" : "off");
    note.textContent = words;
    for (const [i, item] of [...list.children].entries()) {
      const button = item.firstChild;
      if (i === index) button.setAttribute("aria-current", "step");
      else button.removeAttribute("aria-current");
      button.style.setProperty("--done", i < index ? 1 : 0);
    }
    redraw();
  }

  function play({ step: next = step, note: words, keep } = {}) {
    if (!keep) go(next, words);
    pause(false);
    document.dispatchEvent(new CustomEvent("sound-fx", { detail: "packet" }));
    redraw();
  }

  function jump(index) {
    scene.plain?.();
    play({ step: index });
  }

  function pause(value) {
    paused = value;
    hold.setAttribute("aria-pressed", String(paused));
  }

  function draw(time, dt, moving) {
    if (!scene) return;
    const waiting = dive && !dive.out && dive.age < dive.length * .3;
    const flow = moving && !paused && !waiting ? dt : 0;
    clock += flow;
    age += flow;
    if (age >= scene.steps[step].length && !dive) go((step + 1) % scene.steps.length, undefined, false);
    const { length, end = length - 1 } = scene.steps[step];
    if (moving) list.children[step].firstChild.style.setProperty("--done", age / length);
    ctx.globalAlpha = 1;
    scene.draw(pen, { step, age: moving ? age : end, time: moving ? clock : still, dt: flow, moving });
    if (!moving) dive = null;
    if (!dive) return;
    dive.age += dt;
    const t = clamp(dive.age / dive.length);
    picture(dive.out ? 1 - t : t);
    if (t === 1 && !dive.out) dive = null;
  }

  // The object's own picture covers the scene and burns away from its glass outwards.
  function picture(t) {
    const { width, height } = canvas;
    const { area: [x, y, w, h], glass, color } = machine;
    const near = ease(clamp(t * 1.2));
    const zoom = Math.min(width / w, height / h) * (1 + 1.6 * near);
    const focus = [x + w / 2 + (glass[0] - x - w / 2) * near, y + h / 2 + (glass[1] - y - h / 2) * near];
    const reach = clamp((t - .28) / .72) * (Math.hypot(width, height) / 2 + 40);
    ctx.save();
    ctx.beginPath();
    const rim = [];
    for (let v = 0; v < height; v += cell) {
      for (let u = 0; u < width; u += cell) {
        const far = Math.hypot(u + 4 - width / 2, v + 4 - height / 2) + 34 * hash(u * 3 + v * 57);
        if (far < reach) continue;
        ctx.rect(u, v, cell, cell);
        if (reach && far < reach + 16) rim.push([u, v]);
      }
    }
    ctx.clip();
    ctx.fillStyle = "#0b0a18";
    ctx.fillRect(0, 0, width, height);
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(shot, Math.round(width / 2 - focus[0] * zoom), Math.round(height / 2 - focus[1] * zoom), Math.round(shot.width * zoom), Math.round(shot.height * zoom));
    ctx.fillStyle = color;
    ctx.globalAlpha = .75;
    for (const [u, v] of rim) ctx.fillRect(u, v, cell, cell);
    ctx.restore();
  }

  function shrunk() {
    const box = dialog.getBoundingClientRect();
    const view = stage.getBoundingClientRect();
    const from = opener.getBoundingClientRect();
    const { area: [, , w, h], round } = machine;
    const zoom = Math.min(canvas.width / w, canvas.height / h) * unit;
    const x = view.left + view.width / 2 - box.left;
    const y = view.top + view.height / 2 - box.top;
    const half = [w * zoom / 2, h * zoom / 2];
    const inset = [y - half[1], box.width - x - half[0], box.height - y - half[1], x - half[0]].map(n => `${n}px`);
    dialog.style.transformOrigin = `${x}px ${y}px`;
    return {
      transform: `translate(${from.left + from.width / 2 - box.left - x}px, ${from.top + from.height / 2 - box.top - y}px) scale(${from.width / w / zoom})`,
      clipPath: `inset(${inset.join(" ")} round ${round * Math.min(...half)}px)`,
    };
  }

  const whole = { transform: "none", clipPath: "inset(-80px -80px -80px -80px round 12px)" };

  function open(button, subject, next) {
    opener = button;
    machine = subject;
    scene = next;
    shot = world();
    clock = 0;
    title.textContent = scene.title;
    act.textContent = scene.action;
    dialog.style.setProperty("--view", machine.color);
    list.replaceChildren(...scene.steps.map(({ name }, i) => {
      const item = document.createElement("li");
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = name;
      button.addEventListener("click", () => jump(i));
      item.append(button);
      return item;
    }));
    pause(false);
    go(0, undefined, false);
    const root = document.documentElement;
    root.style.setProperty("--scrollbar", `${innerWidth - root.clientWidth}px`);
    dialog.showModal();
    if (lively()) dive = { age: 0, length: 1050, out: false };
    fitted = null;
    fit();
    if (!dive) return;
    dialog.animate([shrunk(), whole], { duration: 640, easing: "cubic-bezier(.22, .8, .18, 1)" });
  }

  function shut() {
    if (dive?.out) return;
    if (!lively()) return dialog.close();
    dive = { age: 0, length: 380, out: true };
    dialog.classList.add("leaving");
    leave = dialog.animate([whole, shrunk()], { duration: 400, easing: "cubic-bezier(.6, 0, .7, .2)", fill: "forwards" });
    leave.onfinish = () => dialog.close();
  }

  dialog.addEventListener("close", () => {
    // A second Escape closes the dialog before this animation ends. It must not close the next view.
    leave?.cancel();
    dialog.classList.remove("leaving");
    dive = null;
    scene = null;
    opener.focus({ preventScroll: true });
  });
  dialog.addEventListener("cancel", event => {
    if (event.target !== dialog) return;
    event.preventDefault();
    shut();
  });
  dialog.addEventListener("click", event => {
    if (event.target !== dialog) return;
    const box = dialog.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) shut();
  });
  dialog.addEventListener("keydown", event => {
    const turn = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
    if (!turn || event.altKey || event.ctrlKey || event.metaKey) return;
    event.preventDefault();
    jump((step + turn + scene.steps.length) % scene.steps.length);
    if (list.contains(document.activeElement)) list.children[step].firstChild.focus();
  });
  dialog.querySelector(".agents-view-close").addEventListener("click", shut);
  act.addEventListener("click", () => play(scene.act(lively())));
  hold.addEventListener("click", () => {
    pause(!paused);
    redraw();
  });

  function under(event) {
    const box = canvas.getBoundingClientRect();
    return scene.hit((event.clientX - box.left) / unit, (event.clientY - box.top) / unit);
  }
  canvas.addEventListener("pointermove", event => {
    canvas.style.cursor = scene && under(event) !== undefined ? "pointer" : "";
  });
  canvas.addEventListener("click", event => {
    const found = under(event);
    if (found !== undefined) play(scene.pick(found));
  });
  new ResizeObserver(fit).observe(stage);

  return { open };
}
