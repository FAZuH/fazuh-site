const music = document.querySelector("#music");
let player;
let enabled = true;

// Each bar pairs a bass and four keys with a melody in swung eighths. 0 is a rest.
const AbMaj9 = [44, 51, 55, 58, 60];
const Gm7 = [43, 50, 53, 58, 62];
const Fm9 = [41, 51, 56, 60, 67];
const Bb13 = [46, 50, 56, 60, 67];
const EbMaj9 = [39, 50, 55, 58, 65];
const Eb69 = [39, 51, 55, 60, 65];
const Cm9 = [48, 51, 55, 58, 62];
const score = [
  [AbMaj9, [72, 0, 70, 0, 67, 70, 0, 75]],
  [Gm7,    [0, 74, 0, 70, 0, 65, 67]],
  [Fm9,    [68, 0, 67, 0, 63, 65, 0, 72]],
  [Bb13,   [0, 70, 0, 65, 0, 0, 67, 70]],
  [EbMaj9, [75, 0, 74, 0, 70, 74, 0, 77]],
  [Cm9,    [0, 75, 0, 70, 0, 67, 63]],
  [Fm9,    [65, 0, 67, 68, 0, 72, 70]],
  [Bb13,   [0, 0, 65, 62, 0, 0, 0, 67]],
  [Cm9,    [0, 70, 72, 0, 74, 0, 75]],
  [Gm7,    [77, 0, 0, 74, 0, 70, 0, 67]],
  [AbMaj9, [68, 0, 70, 72, 0, 75, 0, 79]],
  [Gm7,    [0, 0, 77, 74, 0, 70, 67]],
  [Fm9,    [72, 0, 70, 0, 67, 68, 0, 63]],
  [Bb13,   [0, 65, 0, 67, 0, 70, 0, 74]],
  [EbMaj9, [75, 0, 0, 70, 0, 67, 0, 65]],
  [Eb69,   [63, 0, 0, 0, 0, 0, 67, 70]],
];

const cues = {
  cat: [[0, 67, 77, .17], [.13, 77, 69, .34]],
  select: [[0, 70, 70, .1], [.065, 75, 75, .2]],
  packet: [[0, 79, 82, .08], [.085, 75, 70, .13]],
  train: [[0, 57, 58, .9], [.04, 64, 65, .95], [.4, 58, 57, .7]],
  pour: [[0, 58, 62, .16], [.13, 61, 65, .16], [.26, 64, 68, .16], [.39, 67, 72, .3]],
  served: [[0, 79, 79, .3], [.1, 84, 84, .6]],
  stars: [[0, 75, 75, .7], [.09, 79, 79, .7], [.18, 82, 82, .7], [.28, 89, 89, .9]],
};

function soundtrack(ctx, output) {
  const step = 30 / 84;
  const wave = (...partials) => ctx.createPeriodicWave(new Float32Array(partials.length), partials);
  const keys = wave(0, 1, .17, .09, 0, .04, 0, .02);
  const bass = wave(0, 1, .36, .18, .07);
  const lead = wave(0, 1, .32, .22, 0, .08, .04);
  const echo = ctx.createDelay();
  const send = ctx.createGain();
  const right = ctx.createStereoPanner();
  echo.delayTime.value = step * 1.5;
  send.gain.value = .19;
  right.pan.value = .55;
  echo.connect(send).connect(right).connect(output);

  const hz = key => 440 * 2 ** ((key - 69) / 12);
  function note(voice, key, at, length, volume, endKey = key) {
    const osc = ctx.createOscillator();
    const amp = ctx.createGain();
    osc.setPeriodicWave(voice);
    osc.frequency.setValueAtTime(hz(key), at);
    osc.frequency.exponentialRampToValueAtTime(hz(endKey), at + length * .3);
    amp.gain.setValueAtTime(0, at);
    amp.gain.linearRampToValueAtTime(volume, at + .012);
    amp.gain.exponentialRampToValueAtTime(volume * .34, at + length * .38);
    amp.gain.exponentialRampToValueAtTime(.00003, at + length);
    osc.connect(amp).connect(output);
    if (voice === lead) amp.connect(echo);
    osc.start(at);
    osc.stop(at + length);
    return osc;
  }

  const brush = ctx.createBuffer(1, ctx.sampleRate * .06, ctx.sampleRate);
  const grain = brush.getChannelData(0);
  for (let i = 0; i < grain.length; i++) {
    grain[i] = (Math.random() - .5) * .024 * (1 - i / grain.length) ** 4;
  }

  function bar(index, start) {
    const [[root, ...chord], melody] = score[index];
    const turnaround = index % 8 === 7;
    const at = i => start + step * i + (i % 2 ? .033 : 0);
    chord.forEach((key, i) => {
      note(keys, key, start + i * .029, 2.7, .03);
      if (i > 0 && !turnaround) note(keys, key, at(5) + i * .016, 1.1, .019);
    });
    melody.forEach((key, i) => {
      if (key) note(lead, key, at(i), melody[i + 1] ? .6 : 1.28, i % 2 ? .048 : .057);
    });
    for (const i of turnaround ? [1, 2, 3] : [1, 2, 3, 5, 6, 7]) {
      const tap = ctx.createBufferSource();
      tap.buffer = brush;
      tap.playbackRate.value = i % 2 ? 1.4 : .32;
      tap.connect(output);
      tap.start(at(i));
    }
    note(bass, 48, start, .25, .072, 31);
    if (!turnaround) note(bass, 48, at(index % 2 ? 4 : 5), .22, .055, 31);
    note(bass, root, start + .025, 1.75, .083);
    const pickup = note(bass, root + (index % 2 ? 7 : 12), at(5), .65, .06);
    // Schedule ahead on the audio clock, which freezes when the tab is hidden.
    pickup.onended = () => {
      if (ctx.state !== "closed") bar((index + 1) % score.length, Math.max(start + step * 8, ctx.currentTime));
    };
  }

  bar(0, ctx.currentTime + .03);
  let lastCue = -1;
  return name => {
    const now = ctx.currentTime;
    const waiting = ctx.state !== "running" && now > 0;
    if (waiting || now - lastCue < .07 || !Object.hasOwn(cues, name)) return;
    lastCue = now;
    for (const [delay, from, to, length] of cues[name]) {
      note(lead, from, now + delay, length, .055, to);
    }
  };
}

function stop(fade = false) {
  if (!player) return;
  const { ctx, output } = player;
  player = null;
  let timer;
  function close() {
    clearTimeout(timer);
    window.removeEventListener("pagehide", close);
    if (ctx.state !== "closed") ctx.close();
  }
  if (!fade || document.hidden || ctx.state !== "running") return close();
  output.gain.setTargetAtTime(0, ctx.currentTime, .005);
  window.addEventListener("pagehide", close);
  timer = setTimeout(close, 30);
}

async function syncVisibility() {
  const current = player;
  if (!current) return;
  try {
    if (document.hidden) await current.ctx.suspend();
    else await current.ctx.resume();
  } catch {
    if (player === current) stop();
  }
}

function start() {
  try {
    player = { ctx: new AudioContext() };
    player.output = player.ctx.createGain();
    player.output.connect(player.ctx.destination);
    player.cue = soundtrack(player.ctx, player.output);
    syncVisibility();
  } catch {
    stop();
    setSound(false);
  }
}

function setSound(on) {
  enabled = on;
  music.setAttribute("aria-pressed", String(on));
  music.title = on ? "Mute" : "Unmute";
}

function remember(on) {
  try {
    localStorage.setItem("sound", on ? "on" : "off");
  } catch {}
}

function muted() {
  try {
    return localStorage.getItem("sound") === "off";
  } catch {
    return false;
  }
}

// Browsers keep audio silent until the first click, key or tap.
function wake(event) {
  if (!enabled || player?.ctx.state === "running") return;
  if (event.key === "Escape" || event.ctrlKey || event.metaKey || event.altKey) return;
  if (event.target.closest?.("#music, a[href^='https:']")) return;
  if (player) syncVisibility();
  else start();
}

if (window.AudioContext) {
  setSound(!muted());
  music.hidden = false;
  music.addEventListener("click", () => {
    setSound(!enabled);
    remember(enabled);
    if (enabled) start();
    else stop(true);
  });
  document.addEventListener("click", wake, true);
  document.addEventListener("keydown", wake, true);
  document.addEventListener("sound-fx", event => {
    if (!document.hidden) player?.cue(event.detail);
  });
  document.addEventListener("visibilitychange", syncVisibility);
  window.addEventListener("pagehide", () => stop());
}
