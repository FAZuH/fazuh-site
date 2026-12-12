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

function direction(distance, range) {
  return Math.max(-1, Math.min(1, distance / range));
}

export function trackPointer(catButton) {
  let x = 0;
  let y = 0;

  return function follow(dt, moving) {
    let targetX = 0;
    let targetY = 0;
    const active = moving && pointer !== null;
    if (active) {
      const { left, top, width, height } = catButton.getBoundingClientRect();
      targetX = direction(pointer.x - left - width / 2, 140);
      targetY = direction(pointer.y - top - height / 2, 96);
    }
    const step = moving ? 1 - Math.exp(-dt / 85) : 1;
    x += (targetX - x) * step;
    y += (targetY - y) * step;
    return { x, y, active };
  };
}
