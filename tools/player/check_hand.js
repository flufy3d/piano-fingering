/* node check_hand.js <player-data.json> : does every stroke land on its key with bones of constant length, and is the motion calm? */
const fs = require("fs"), M = require("./hand.js"), { keyX, isBlack } = require("./keyboard.js");
const D = JSON.parse(fs.readFileSync(process.argv[2])), S8 = 30 / D.tempo, END = D.bars * D.bar * S8;
const N = D.notes.map(([t, d, m, f, h, v]) => ({ t: t * S8, off: (t + d) * S8, m, f, h, v })).sort((a, b) => a.t - b.t || a.m - b.m);
const t0 = Date.now(), hands = [1, 2].map(h => M.plan(N, h, END, keyX, isBlack)).filter(h => h.ev.length), ms = Date.now() - t0;
const FPS = 60, bad = [], fast = [], bones = []; let strikes = 0, stretch = 0, cross = 0, frames = 0, palmMax = 0, miss = 0;
for (const H of hands) {
  for (const n of H.ns) for (const t of [n.t, Math.max(n.t, n.up - .001)]) {
    const f = H.at(t).fingers[n.f], [x, y] = f.joints[3], e = Math.hypot(x - n.x, y - n.y); if (t === n.t) strikes++; miss = Math.max(miss, e);
    if (e > 1.5) bad.push({ hand: "RL"[H.h - 1], bar: Math.floor(n.t / S8 / D.bar) + 1, finger: n.f, off_mm: +e.toFixed(1), at: t === n.t ? "strike" : "release" });
  }
  let prev;
  for (let k = 0; k < END * FPS; k++) {
    const P = H.at(k / FPS); frames++;
    for (let f = 1; f <= 5; f++) { const j = P.fingers[f].joints; for (let b = 0; b < 3; b++) stretch = Math.max(stretch, Math.abs(Math.hypot(...j[b].map((v, i) => v - j[b + 1][i])) - M.BONES[f][b]));
      if (prev) { const v = Math.hypot(j[3][0] - prev.fingers[f].joints[3][0], j[3][1] - prev.fingers[f].joints[3][1]); if (v > 25) fast.push([+v.toFixed(0), "RL"[H.h - 1], f, Math.floor(k / FPS / S8 / D.bar) + 1]) } }
    for (let f = 2; f < 5; f++) if ((P.fingers[f + 1].joints[3][0] - P.fingers[f].joints[3][0]) * H.dir < 6) cross++;
    if (prev) palmMax = Math.max(palmMax, Math.hypot(P.palm[0] - prev.palm[0], P.palm[1] - prev.palm[1])); prev = P;
  }
}
console.log(JSON.stringify({ strikes, off_key: bad.length, worst_miss_mm: +miss.toFixed(2), bone_length_error_mm: +stretch.toFixed(4), fast_tip_frames: fast.length, fastest: fast.sort((a, b) => b[0] - a[0]).slice(0, 5), crossed_finger_frames: cross, frames, palm_max_mm_per_frame: +palmMax.toFixed(1), plan_ms: ms }));
if (bad.length) console.log(JSON.stringify(bad.slice(0, 12)));
process.exit(bad.length || stretch > .01 ? 1 : 0);
