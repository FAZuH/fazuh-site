const preference = matchMedia("(prefers-reduced-motion: reduce)");
const control = document.querySelector("#motion");
const visible = new Set();
const interval = 1000 / 30;
let moving = !preference.matches;
let queued = false;

function queueFrame() {
  if (queued || document.hidden || !visible.size) return;
  queued = true;
  requestAnimationFrame(frame);
}

function frame(now) {
  queued = false;
  if (document.hidden) return;
  if (moving) queueFrame();
  for (const scene of visible) {
    if (!moving && !scene.dirty) continue;
    if (moving && now < scene.next - 1) continue;
    const dt = scene.last === null ? 0 : now - scene.last;
    scene.time += dt;
    scene.last = moving ? now : null;
    scene.next = (now - scene.next >= interval ? now : scene.next) + interval;
    scene.dirty = false;
    scene.render(scene.time, dt, moving);
  }
}

function refresh() {
  for (const scene of visible) {
    scene.last = null;
    scene.next = 0;
    scene.dirty = true;
  }
  queueFrame();
}

function setMotion(enabled) {
  moving = enabled;
  document.documentElement.dataset.motion = moving ? "on" : "off";
  if (control) {
    control.setAttribute("aria-pressed", String(moving));
    control.title = moving ? "Pause animations" : "Play animations";
    control.hidden = false;
  }
  refresh();
}

setMotion(moving);
control?.addEventListener("click", () => setMotion(!moving));
preference.addEventListener("change", () => setMotion(!preference.matches));
document.addEventListener("visibilitychange", refresh);

export function animate(element, render) {
  const scene = { render, time: 0, last: null, next: 0, dirty: true };
  function redraw() {
    scene.dirty = true;
    if (visible.has(scene)) queueFrame();
  }

  const observer = new IntersectionObserver(entries => {
    if (!entries.at(-1).isIntersecting) {
      visible.delete(scene);
      return;
    }
    visible.add(scene);
    scene.last = null;
    scene.next = 0;
    redraw();
  });
  observer.observe(element);
  return redraw;
}
