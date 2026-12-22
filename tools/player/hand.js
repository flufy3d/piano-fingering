/* Hand model: a rigid palm with bones of constant length, posed by inverse kinematics.  No drawing in here.

   Units are millimetres.  x runs along the keyboard, y toward the player, z up; z = 0 is the top of a white key.
   Local hand space: origin at the knuckle of the middle finger, thumb side = -x for BOTH hands (the left hand is mirrored by `dir`).
   Nothing may stretch: a finger reaches a key only by bending, spreading, or by the palm moving there. */
const HandModel = (() => {
  // bone lengths of an average adult hand; the last one includes the soft fingertip
  const BONES = [null, [46.2, 31.6, 25.4], [39.8, 22.4, 19.6], [44.6, 26.3, 21.4], [41.4, 25.7, 21.3], [32.7, 18.1, 19.7]];
  // where each chain starts: thumb at the wrist (its metacarpal moves), the others at the knuckle
  const ROOT = [null, [-24, 64, 24], [-20, 3, 35], [0, 0, 37], [19, 5, 35], [35, 14, 30]];
  // relaxed fingertips over five neighbouring white keys
  const REST = [null, [-47, -22], [-23.5, -48], [0, -55], [23.5, -48], [45, -34]];
  const GIVE = [null, [26, 15], [13, 14], [11, 14], [11, 14], [15, 14]];      // how willingly a tip leaves its rest place, x and y
  const LEN = BONES.map(b => b && b[0] + b[1] + b[2]), LIFT = 13, HOME = 160, BLACK_Z = 12, MAX = .985, FPS = 60;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = x => { x = clamp(x, 0, 1); return x * x * x * (x * (6 * x - 15) + 10) };

  const toWorld = (p, dir, x, y) => { const c = Math.cos(p[2]), s = Math.sin(p[2]); return [p[0] + dir * (x * c - y * s), p[1] + x * s + y * c] };
  const toLocal = (p, dir, x, y) => { const c = Math.cos(p[2]), s = Math.sin(p[2]), dx = dir * (x - p[0]), dy = y - p[1]; return [dx * c + dy * s, dy * c - dx * s] };
  const reach = (f, l, z) => Math.hypot(l[0] - ROOT[f][0], l[1] - ROOT[f][1], z - ROOT[f][2]);

  /* bend a three-bone chain so that it spans exactly from its root to the tip; returns the 4 joints in local space */
  function bend(f, tip) {
    const [a, b, c] = BONES[f], r = ROOT[f], d = [tip[0] - r[0], tip[1] - r[1], tip[2] - r[2]], D = Math.hypot(...d), k = f === 1 ? 1 : .6;
    const chain = q => [a + b * Math.cos(q) + c * Math.cos(q * (1 + k)), b * Math.sin(q) + c * Math.sin(q * (1 + k))];
    let lo = 0, hi = 1.95; for (let i = 0; i < 22; i++) { const q = (lo + hi) / 2; Math.hypot(...chain(q)) > D ? lo = q : hi = q }
    const [ex, ey] = chain(lo), E = Math.hypot(ex, ey), u = d.map(v => v / (D || 1));
    let v = f === 1 ? [-.9, 0, .45] : [0, 0, 1]; const dot = v[0] * u[0] + v[1] * u[1] + v[2] * u[2];      // joints bulge up; the thumb's bulge outward
    v = v.map((q, i) => q - dot * u[i]); const n = Math.hypot(...v) || 1; v = v.map(q => q / n);
    const at = (x, y) => { const p = (x * ex + y * ey) / E, h = (x * ey - y * ex) / E; return [0, 1, 2].map(i => r[i] + u[i] * p + v[i] * h) };
    return [r, at(a, 0), at(a + b * Math.cos(lo), b * Math.sin(lo)), at(ex, ey)];
  }

  /* palm position for a set of wanted fingertips: least squares, three unknowns (x, y, turn) */
  function residuals(p, pins, dir, prev, out) {
    let n = 0;
    out[n++] = (p[0] - prev[0]) / 90; out[n++] = (p[1] - prev[1]) / 60; out[n++] = (p[1] - HOME) / 45; out[n++] = p[2] / .13;
    for (const q of pins) {
      const [wx, wy] = toWorld(p, dir, ...REST[q.f]), y = q.y ?? clamp(wy, q.lo, q.hi), l = toLocal(p, dir, q.x, y);
      out[n++] = q.w * (l[0] - REST[q.f][0]) / GIVE[q.f][0]; out[n++] = q.w * (l[1] - REST[q.f][1]) / GIVE[q.f][1];
      out[n++] = (q.held ? 1 : q.w) * Math.max(0, reach(q.f, l, q.z) - LEN[q.f] * .965) * 1.6 + (q.f > 1 ? q.w * Math.max(0, LEN[q.f] * .66 - reach(q.f, l, q.z)) * .5 : 0);
    }
    return n;
  }
  function solve(p, pins, dir, prev, rounds) {
    p = [...p]; const r0 = [], r1 = [], J = [[], [], []], H = [.01, .01, .0005];
    for (let it = 0; it < rounds; it++) {
      const n = residuals(p, pins, dir, prev, r0);
      for (let k = 0; k < 3; k++) { const s = p[k]; p[k] += H[k]; residuals(p, pins, dir, prev, r1); p[k] = s; for (let i = 0; i < n; i++) J[k][i] = (r1[i] - r0[i]) / H[k] }
      const A = [0, 1, 2].map(i => [0, 1, 2, 3].map(j => { let s = 0; for (let m = 0; m < n; m++) s += J[i][m] * (j < 3 ? J[j][m] : -r0[m]); return s }));
      for (let i = 0; i < 3; i++) for (let j = i + 1; j < 3; j++) { const m = A[j][i] / A[i][i]; for (let k = i; k < 4; k++) A[j][k] -= m * A[i][k] }
      const d = []; for (let i = 2; i >= 0; i--) d[i] = (A[i][3] - (i < 2 ? A[i][2] * d[2] : 0) - (i < 1 ? A[i][1] * d[1] : 0)) / A[i][i];
      p[0] += clamp(d[0], -60, 60); p[1] += clamp(d[1], -30, 30); p[2] = clamp(p[2] + clamp(d[2], -.15, .15), -.45, .45);
    }
    return p;
  }

  /* notes: [{t, off, m, f, h, v}] of the whole piece in seconds; keyX(midi), isBlack(midi) */
  function plan(all, h, END, keyX, isBlack) {
    const dir = h === 1 ? 1 : -1, ns = all.filter(n => n.h === h).map(n => ({ ...n })), on = [...new Set(ns.map(n => n.t))];
    const groups = new Map(on.map(t => [t, ns.filter(n => n.t === t)])), byF = [null, 1, 2, 3, 4, 5].map(f => f && ns.filter(n => n.f === f));
    ns.forEach(n => { const b = isBlack(n.m); n.x = keyX(n.m); n.z = b ? BLACK_Z : 0; [n.lo, n.hi] = b ? [60, n.f === 1 ? 90 : 86] : n.f === 1 ? [114, 141] : [99, 138] });
    on.forEach((t, i) => {                       // when each key is let go
      const nt = on[i + 1], next = groups.get(nt) || [];
      for (const n of groups.get(t)) {
        const same = ns.find(o => o.t > t && (o.m === n.m || o.f === n.f));
        n.up = same && !same.v && same.m === n.m ? same.t + .08 : Math.min(n.off - .02, same ? same.t - (same.m === n.m && same.f === n.f ? .08 : .12) : 1e9);
        const leap = next.some(o => Math.abs((o.x - n.x) * dir - (REST[o.f][0] - REST[n.f][0])) > 75);
        if (leap && (!same || same.v)) n.up = Math.min(n.up, nt - Math.min(.3, (nt - t) * .7));
        n.up = Math.max(n.up, n.t + .05);
      }
    });
    if (!on.length) return { h, dir, ns, ev: [] };
    // where on its key each finger lands: wherever a comfortable palm puts it
    let p = [groups.get(on[0]).reduce((s, n) => s + n.x - dir * REST[n.f][0], 0) / groups.get(on[0]).length, HOME, 0];
    // the palm sets off for a note only once the stroke before it has landed
    on.forEach((t, i) => groups.get(t).forEach(n => n.go = Math.min(t - .08, Math.max(t - .45, i ? on[i - 1] + .03 : -9))));
    const start = p; let live = [];
    on.forEach((t, i) => {
      live = live.filter(n => n.up > t + .02);
      const fresh = groups.get(t), soon = on[i + 1] - t < .5 ? groups.get(on[i + 1]) : [];
      const pins = [...live.map(n => ({ f: n.f, x: n.x, z: n.z, y: n.y, w: 1, held: 1 })), ...fresh.map(n => ({ f: n.f, x: n.x, z: n.z, lo: n.lo, hi: n.hi, w: 1, held: 1 })),
        ...soon.filter(o => ![...live, ...fresh].some(n => n.f === o.f)).map(n => ({ f: n.f, x: n.x, z: n.z, lo: n.lo, hi: n.hi, w: .3 }))];
      p = solve(p, pins, dir, p, 12);
      fresh.forEach(n => n.y = clamp(toWorld(p, dir, ...REST[n.f])[1], n.lo, n.hi)); live.push(...fresh);
    });
    // palm path at 60 Hz, then smoothed without delay
    const F = Math.ceil(END * FPS) + 2, raw = [0, 1, 2].map(() => new Float64Array(F)); p = start; let a = 0;
    for (let k = 0; k < F; k++) {
      const t = k / FPS, pins = []; while (a < ns.length && ns[a].t < t - 8) a++;
      for (let i = a; i < ns.length && ns[i].t < t + .45; i++) {
        const n = ns[i], w = t < n.t ? ease((t - n.go) / (n.t - .03 - n.go)) : t <= n.up ? 1.6 : 1.6 * (1 - ease((t - n.up) / .2));
        if (w > .001) pins.push({ f: n.f, x: n.x, y: n.y, z: n.z, w, held: t > n.t - .03 && t <= n.up });
      }
      p = solve(p, pins, dir, p, 3); for (let c = 0; c < 3; c++) raw[c][k] = p[c];
    }
    const G = [-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5].map(i => [i, Math.exp(-i * i / 8)]), S = G.reduce((s, g) => s + g[1], 0);
    const path = raw.map(r => Float32Array.from(r, (_, k) => G.reduce((s, [i, g]) => s + g * r[clamp(k + i, 0, F - 1)], 0) / S));
    const palm = t => { const u = clamp(t * FPS, 0, F - 1.001), i = Math.floor(u), r = u - i; return path.map(q => q[i] * (1 - r) + q[i + 1] * r) };
    // a key is let go early when the moving palm would otherwise tear the finger off it
    for (const n of ns) for (let t = n.t; t <= n.up; t += 1 / 480) if (reach(n.f, toLocal(palm(t), dir, n.x, n.y), n.z) > LEN[n.f] * .999) { n.up = Math.max(n.t + .03, t - 1 / 480); break }
    byF.forEach(q => q && q.forEach((n, i) => n.from = Math.max(n.t - .22, i ? q[i - 1].up : -9)));
    const down = (n, t) => t < n.t ? ease((t - n.t + .06) / .06) : t <= n.up ? 1 : 1 - ease((t - n.up) / .1);
    const seek = (q, t) => { let lo = 0, hi = q.length; while (lo < hi) { const m = lo + hi >> 1; q[m].t < t ? lo = m + 1 : hi = m } return lo };

    function at(t) {
      const p = palm(t), tip = [], hold = [0, 0, 0, 0, 0, 0], D = [], cur = [];
      for (let f = 1; f <= 5; f++) {
        const q = byF[f], j = seek(q, t); let l = [REST[f][0], REST[f][1], LIFT]; D[f] = 0; cur[f] = null;
        for (const n of [q[j - 1], q[j]]) {
          if (!n) continue;
          const w = t < n.t ? ease((t - n.from) / Math.max(.02, n.t - .015 - n.from)) : t <= n.up ? 1 : 1 - ease((t - n.up) / .14); if (w <= 0) continue;
          const d = down(n, t), k = toLocal(p, dir, n.x, n.y); hold[f] = Math.max(hold[f], w);
          l = [l[0] + (k[0] - l[0]) * w, l[1] + (k[1] - l[1]) * w, l[2] * (1 - w) + w * (n.z + (1 - d) * LIFT)]; if (d > D[f]) { D[f] = d; cur[f] = n }
        }
        tip[f] = l;
      }
      // idle fingers go along with their busy neighbours, and never cross them
      const shift = tip.map((l, f) => l && l[0] - REST[f][0]);
      for (let f = 2; f <= 5; f++) { let s = 0, w = .5; for (let g = 2; g <= 5; g++) if (g !== f) { const k = hold[g] * .5 ** (Math.abs(g - f) - 1); s += k * shift[g]; w += k } tip[f][0] += (1 - hold[f]) * s / w }
      for (let it = 0; it < 5; it++) for (let f = 2; f < 5; f++) {
        const gap = 16.5 - (tip[f + 1][0] - tip[f][0]), a = 1 - hold[f], b = 1 - hold[f + 1], k = gap / Math.max(1, a + b); if (gap > 0) { tip[f][0] -= k * a; tip[f + 1][0] += k * b }
      }
      const fingers = [null]; let short = 0;
      for (let f = 1; f <= 5; f++) {
        const l = tip[f], r = ROOT[f], R = reach(f, l, l[2]), m = LEN[f] * MAX;
        if (R > m) { if (D[f] > .5) short = Math.max(short, R - LEN[f]); const k = m / R; if (D[f] <= .5 || R > LEN[f]) for (let i = 0; i < 3; i++) l[i] = r[i] + (l[i] - r[i]) * k }
        fingers[f] = { d: D[f], cur: cur[f], joints: bend(f, l).map(j => [...toWorld(p, dir, j[0], j[1]), j[2]]) };
      }
      return { palm: p, dir, fingers, short, world: (x, y) => toWorld(p, dir, x, y) };
    }
    return { h, dir, ns, ev: on.map(t => ({ t })), at };
  }
  return { plan, BONES, ROOT, REST, LEN };
})();
if (typeof module !== "undefined") module.exports = HandModel;
