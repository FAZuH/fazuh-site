// Per second. A lower head number means more delay.
const chase = { eye: 12.8, head: 6 };
const settle = { eye: 9, head: 4.8 };
const near = .02;
let pointer = null;

function updatePointer(event) {
  pointer = event.pointerType === "mouse" ? { x: event.clientX, y: event.clientY } : null;
}

function clearPointer() {
  pointer = null;
}

window.addEventListener("pointermove", updatePointer, true);
window.addEventListener("pointerdown", updatePointer, true);
window.addEventListener("pointerout", event => {
  if (!event.relatedTarget) clearPointer();
});
window.addEventListener("pointercancel", clearPointer);
window.addEventListener("blur", clearPointer);
document.addEventListener("visibilitychange", clearPointer);

function direction(distance, depth, limit) {
  const degrees = Math.atan2(distance, depth) * 180 / Math.PI;
  return Math.max(-1, Math.min(1, degrees / limit));
}

function look(button) {
  const { left, top, width, height } = button.getBoundingClientRect();
  const dx = pointer.x - left - width / 2;
  const dy = pointer.y - top - height / 2;
  const depth = Math.max(160, 2 * height);
  return { x: direction(dx, depth, 75), y: direction(dy, Math.hypot(dx, depth), 45) };
}

// Exact at any frame rate: the eyes fade to the goal, the head is a critically damped spring behind them.
function ease(axis, goal, { eye, head }, seconds) {
  const gap = axis.eye - goal;
  const lead = gap * (head / (head - eye)) ** 2;
  const lag = axis.head - goal - lead;
  const push = axis.speed + eye * lead + head * lag;
  const eyeFade = Math.exp(-eye * seconds);
  const headFade = Math.exp(-head * seconds);
  axis.eye = goal + gap * eyeFade;
  axis.head = goal + lead * eyeFade + (lag + push * seconds) * headFade;
  axis.speed = (push - head * (lag + push * seconds)) * headFade - eye * lead * eyeFade;

  const left = Math.max(Math.abs(axis.eye - goal), Math.abs(axis.head - goal), Math.abs(axis.speed) / head);
  if (left > near) return true;
  axis.eye = goal;
  axis.head = goal;
  axis.speed = 0;
  return false;
}

export function trackPointer(button, rest = { x: 0, y: 0 }) {
  const turn = { eye: rest.x, head: rest.x, speed: 0 };
  const nod = { eye: rest.y, head: rest.y, speed: 0 };
  let goal = rest;

  return function follow(dt, moving, glance = null) {
    const target = moving && (pointer ? look(button) : glance);
    if (!target) goal = rest;
    else if (Math.hypot(target.x - goal.x, target.y - goal.y) > near) goal = target;
    const pace = target ? chase : settle;
    const seconds = moving ? Math.min(dt, 100) / 1000 : 60;
    const turning = ease(turn, goal.x, pace, seconds);
    const nodding = ease(nod, goal.y, pace, seconds);
    const active = Boolean(target) || turning || nodding;
    return { x: turn.head, y: nod.head, eyeX: turn.eye, eyeY: nod.eye, active };
  };
}
