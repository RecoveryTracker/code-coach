"""The Leap starter: run, jump, reach the flag."""

from code_coach.yourgame import Mod, Starter, after, before

CODE = """\
// ── Set up ──
const canvas = document.querySelector('canvas');
const ctx = canvas.getContext('2d');

const GRAVITY = 1500;
const JUMP = 560;
const player = { x: 30, y: 262, w: 22, h: 28, vx: 0, vy: 0, speed: 180, onGround: false };
let platforms = [
  { x: 0, y: 290, w: 150, h: 30 },
  { x: 190, y: 240, w: 80, h: 12 },
  { x: 310, y: 190, w: 70, h: 12 },
  { x: 400, y: 130, w: 80, h: 12 },
];
let goal = { x: 445, y: 98, w: 14, h: 32 };
let state = 'playing';

// ── Keys ──
const keys = new Set();
addEventListener('keydown', (e) => {
  if (e.repeat) return;
  keys.add(e.key);
  if (e.key === 'ArrowUp' && player.onGround) jump();
  if (e.key === 'Enter' && state === 'won') restart();
});
addEventListener('keyup', (e) => keys.delete(e.key));

// ── Rules ──
function jump() {
  player.vy = -JUMP;
  player.onGround = false;
}

function toStart() {
  player.x = 30;
  player.y = 262;
  player.vy = 0;
}

function win() {
  state = 'won';
}

function restart() {
  toStart();
  state = 'playing';
}

function touching(a, b) {
  return a.x < b.x + b.w && b.x < a.x + a.w &&
         a.y < b.y + b.h && b.y < a.y + a.h;
}

function update(dt) {
  if (state !== 'playing') return;

  player.vx = 0;
  if (keys.has('ArrowLeft')) player.vx = -player.speed;
  if (keys.has('ArrowRight')) player.vx = player.speed;
  player.x += player.vx * dt;
  player.x = Math.max(0, Math.min(canvas.width - player.w, player.x));

  const feetBefore = player.y + player.h;
  player.vy += GRAVITY * dt;
  player.y += player.vy * dt;
  player.onGround = false;
  for (const p of platforms) {
    const over = player.x < p.x + p.w && player.x + player.w > p.x;
    if (over && feetBefore <= p.y && player.y + player.h >= p.y) {
      player.y = p.y - player.h;
      player.vy = 0;
      player.onGround = true;
    }
  }

  if (player.y > canvas.height) toStart();
  if (touching(player, goal)) win();
}

// ── Picture ──
function draw() {
  ctx.fillStyle = '#10141f';
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  ctx.fillStyle = '#4a5568';
  for (const p of platforms) ctx.fillRect(p.x, p.y, p.w, p.h);

  ctx.fillStyle = '#fc8181';
  ctx.fillRect(goal.x, goal.y, goal.w, goal.h);

  ctx.fillStyle = '#4fd1c5';
  ctx.fillRect(player.x, player.y, player.w, player.h);

  ctx.fillStyle = 'white';
  ctx.font = '16px monospace';
  if (state === 'won') ctx.fillText('You made it! Press Enter', 130, 60);
}

// ── Every frame ──
let last = 0;
function loop(time) {
  const dt = Math.min((time - last) / 1000, 1 / 30);
  last = time;
  update(dt);
  draw();
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
"""

HELPERS = """
get('player'); get('platforms'); get('goal'); get('state');
// Stand the player still at a place.
const put = (x, y) => Object.assign(player, { x, y, vx: 0, vy: 0 });
const stand = () => {
  put(30, 262);
  cc.frames(10);
  expect(player.onGround, 'The player is not standing on the first platform (player.onGround is false).');
};
const atStart = () => Math.abs(player.x - 30) < 12 && Math.abs(player.y - 262) < 12;
// Jump with the key held for n frames; gives back how high it went.
const jumpFor = (n) => {
  stand();
  const y = player.y;
  let top = y;
  cc.press('ArrowUp');
  for (let i = 0; i < 60; i++) {
    if (i === n) cc.release('ArrowUp');
    cc.frames(1);
    top = Math.min(top, player.y);
  }
  cc.release('ArrowUp');
  return y - top;
};
const toGoal = () => { put(goal.x, goal.y); cc.frames(2); };
const middleOf = (o) => ({ x: o.x + (o.w || 0) / 2, y: o.y + (o.h || 0) / 2 });
const putOn = (o) => { const m = middleOf(o); put(m.x - player.w / 2, m.y - player.h / 2); };
"""

HEALTH = """
cc.frames(30);
for (const key of ['ArrowRight', 'ArrowUp', 'ArrowLeft', 'Shift', ' ']) {
  cc.press(key); cc.frames(40); cc.release(key);
}
cc.frames(300);
for (let i = 0; i < 6 && state !== 'won'; i++) toGoal();
expect(state === 'won', 'Touching the flag no longer wins the game.');
cc.press('Enter'); cc.release('Enter');
cc.frames(60);
expect(state === 'playing', 'Enter no longer starts the game again.');
expect(cc.drawn().length > 1, 'Your game runs, but it draws nothing.');
"""

STARTER = Starter(
    id="leap", name="Leap", order=30, code=CODE, helpers=HELPERS, health=HEALTH,
    blurb="Run, jump and reach the flag. The most room to build: every mod changes how the level plays.",
    controls="Left and right arrows run, up jumps. Enter plays again.",
    names=("player", "platforms", "goal", "state"),
    mods=(
        Mod("run", "Run", 1, "Two keys at once",
            "Hold Shift to run faster.",
            "After the arrows have set player.vx, make it bigger if keys has 'Shift'.",
            """
const walk = () => { stand(); const x = player.x; cc.press('ArrowRight'); cc.frames(12); cc.release('ArrowRight'); return player.x - x; };
const normal = walk();
cc.press('Shift');
const fast = walk();
cc.release('Shift');
expect(normal > 5, 'The player no longer walks without Shift.');
expect(fast > normal * 1.25, 'With Shift held the player went ' + Math.round(fast) + ' pixels, and without it ' + Math.round(normal) + '.');
""",
            (after("if (keys.has('ArrowRight')) player.vx = player.speed;",
                   "  if (keys.has('Shift')) player.vx *= 1.6;"),)),
        Mod("clock", "Stopwatch", 1, "Adding up time",
            "Show how many seconds this run has taken. It stops when you win.",
            "Start at 0 and add dt in update(), which only runs while you play. toFixed(1) keeps one decimal.",
            """
const numbers = () => cc.texts().map((t) => parseFloat((t.match(/[0-9]+([.][0-9]+)?/) || ['x'])[0]));
stand();
const a = numbers();
cc.frames(120);
const b = numbers();
const at = b.findIndex((n, i) => n - a[i] > 0.9 && n - a[i] < 3.1);
expect(at >= 0, 'I waited 2 seconds and no number on the screen went up by 2.');
for (let i = 0; i < 6 && state !== 'won'; i++) toGoal();
const c = numbers();
cc.frames(120);
expect(numbers()[at] === c[at], 'The clock keeps going after you win.');
cc.press('Enter'); cc.release('Enter');
cc.frames(1);
expect(numbers()[at] < 0.5 || numbers()[at] < c[at], 'Playing again should start the clock from 0.');
""",
            (after("let state = 'playing';", "let seconds = 0;"),
             after("state = 'playing';", "  seconds = 0;"),
             after("if (state !== 'playing') return;", "  seconds += dt;"),
             after("ctx.font = '16px monospace';", "  ctx.fillText(`Time: ${seconds.toFixed(1)}`, 10, 22);"))),
        Mod("coins", "Gold", 1, "A list of things to collect",
            "Put at least 3 `coins` in the level. Touching one takes it away and adds 1 to `score`.",
            "Give each coin x, y, w and h, and touching(player, coin) works on it. filter() removes the ones you took.",
            """
get('coins', 'Keep them in a top-level list called `coins`.');
get('score', 'Keep the count in a top-level `score`.');
expect(coins.length >= 3, 'There are ' + coins.length + ' coins.');
const places = coins.map((c) => middleOf(c));
places.forEach((p, i) => {
  if (state !== 'playing') return;
  const had = score;
  putOn(p); cc.frames(1);
  expect(score === had + 1, 'I touched coin ' + (i + 1) + ' and score went from ' + had + ' to ' + score + '.');
  putOn(p); cc.frames(1);
  expect(score === had + 1, 'I touched the same coin twice and it counted twice.');
});
""",
            (after("let state = 'playing';", """
const allCoins = [
  { x: 82, y: 232, w: 14, h: 14 },
  { x: 222, y: 205, w: 14, h: 14 },
  { x: 338, y: 125, w: 14, h: 14 },
];
let coins = allCoins;
let score = 0;
"""),
             after("state = 'playing';", "  coins = allCoins;\n  score = 0;"),
             before("if (player.y > canvas.height) toStart();", """
  for (const c of coins) {
    if (touching(player, c)) score += 1;
  }
  coins = coins.filter((c) => !touching(player, c));
"""),
             before("ctx.fillStyle = 'white';", """
  ctx.fillStyle = 'gold';
  for (const c of coins) ctx.fillRect(c.x, c.y, c.w, c.h);
"""),
             after("ctx.font = '16px monospace';", "  ctx.fillText(`Coins: ${score}`, 10, 44);"))),
        Mod("spikes", "Spikes", 1, "Danger zones",
            "Add `spikes`. Touching one sends you back to the start.",
            "Make a list like platforms. toStart() already does the sending back.",
            """
get('spikes', 'Keep them in a top-level list called `spikes`.');
expect(spikes.length > 0, '`spikes` is empty.');
for (const s of spikes) {
  putOn(s); cc.frames(2);
  expect(atStart(), 'I touched a spike and the player did not go back to the start.');
  expect(cc.drawn().some((c) => Math.abs(c.args[0] - s.x) < 20 && Math.abs(c.args[1] - s.y) < 20), 'I can\\'t see the spike on the screen.');
}
""",
            (after("let state = 'playing';", "const spikes = [{ x: 250, y: 232, w: 16, h: 8 }];"),
             before("if (player.y > canvas.height) toStart();",
                    "  if (spikes.some((s) => touching(player, s))) toStart();"),
             before("ctx.fillStyle = 'white';", """
  ctx.fillStyle = 'tomato';
  for (const s of spikes) ctx.fillRect(s.x, s.y, s.w, s.h);
"""))),
        Mod("double", "Double jump", 2, "Remembering what you've used",
            "Press up in the air for one more jump. You get it back when you land.",
            "Keep an `airJump` that is true. Using it makes it false, and landing makes it true again.",
            """
const tap = () => { cc.press('ArrowUp'); cc.release('ArrowUp'); };
const again = () => { cc.press('ArrowUp'); const v = (cc.frames(1), player.vy); cc.frames(12); cc.release('ArrowUp'); return v; };
stand();
again();
cc.frames(12);
expect(!player.onGround, 'The player did not jump.');
expect(again() < -150, 'I pressed up in the air and there was no second jump.');
cc.frames(12);
expect(!player.onGround && again() > -150, 'A third jump in the air should not work.');
stand();
again();
cc.frames(12);
expect(again() < -150, 'After landing, the second jump did not come back.');
""",
            (after("let state = 'playing';", "let airJump = true;"),
             before("if (e.key === 'ArrowUp' && player.onGround) jump();", """
  if (e.key === 'ArrowUp' && !player.onGround && airJump) {
    airJump = false;
    jump();
  }
"""),
             after("player.onGround = true;", "      airJump = true;"))),
        Mod("hop", "Short hops", 2, "Reacting to letting go",
            "Let go of up early for a small hop. Hold it for a full jump.",
            "Going up means player.vy is below 0. When up is let go, make it smaller, on keyup.",
            """
const tap = jumpFor(2);
const full = jumpFor(50);
expect(full > 60, 'Holding up only jumps ' + Math.round(full) + ' pixels high.');
expect(tap > 3, 'A quick tap does not jump at all.');
expect(tap < full * 0.7, 'A quick tap jumps ' + Math.round(tap) + ' pixels and a long press ' + Math.round(full) + '.');
""",
            (after("addEventListener('keyup', (e) => keys.delete(e.key));", """
addEventListener('keyup', (e) => {
  if (e.key === 'ArrowUp' && player.vy < -200) player.vy = -200;
});
"""),)),
        Mod("springs", "Springs", 2, "Turning a fall into a jump",
            "Add `springs` that throw you higher than you can jump.",
            "When the player touches one, set player.vy to a bigger upward speed than JUMP.",
            """
get('springs', 'Keep them in a top-level list called `springs`.');
expect(springs.length > 0, '`springs` is empty.');
const normal = jumpFor(50);
const s = springs[0];
put(middleOf(s).x - player.w / 2, s.y - player.h - 30);
let top = s.y;
for (let i = 0; i < 90; i++) { cc.frames(1); if (i > 12) top = Math.min(top, player.y + player.h); }
expect(s.y - top > normal * 1.15, 'The spring threw me ' + Math.round(s.y - top) + ' pixels up. A jump goes ' + Math.round(normal) + '.');
""",
            (after("let state = 'playing';", "const springs = [{ x: 112, y: 282, w: 20, h: 8 }];"),
             before("if (player.y > canvas.height) toStart();", """
  for (const s of springs) {
    if (player.vy >= 0 && touching(player, s)) player.vy = -800;
  }
"""),
             before("ctx.fillStyle = 'white';", """
  ctx.fillStyle = 'violet';
  for (const s of springs) ctx.fillRect(s.x, s.y, s.w, s.h);
"""))),
        Mod("walker", "Someone lives here", 2, "Turning around",
            "Add `walkers` that go back and forth. Touching one sends you to the start.",
            "Give each a vx. When it reaches an end of its walk, make vx point the other way.",
            """
get('walkers', 'Keep them in a top-level list called `walkers`.');
expect(walkers.length > 0, '`walkers` is empty.');
stand();
let way = 0, turns = 0, x = walkers[0].x, low = x, high = x;
for (let i = 0; i < 900; i++) {
  cc.frames(1);
  const now = walkers[0].x, d = Math.sign(now - x);
  if (d && way && d !== way) turns += 1;
  if (d) way = d;
  x = now; low = Math.min(low, x); high = Math.max(high, x);
}
expect(high - low > 10, 'The walker does not move.');
expect(turns >= 2, 'I watched for 15 seconds and it turned around ' + turns + ' time(s).');
expect(low >= -5 && high <= 485, 'It walks off the screen.');
putOn(walkers[0]); cc.frames(2);
expect(atStart(), 'I touched the walker and the player did not go back to the start.');
""",
            (after("let state = 'playing';", "const walkers = [{ x: 320, y: 172, w: 16, h: 18, vx: 40 }];"),
             before("if (player.y > canvas.height) toStart();", """
  for (const w of walkers) {
    w.x += w.vx * dt;
    if (w.x < 310) w.vx = 40;
    if (w.x > 364) w.vx = -40;
    if (touching(player, w)) toStart();
  }
"""),
             before("ctx.fillStyle = 'white';", """
  ctx.fillStyle = 'orange';
  for (const w of walkers) ctx.fillRect(w.x, w.y, w.w, w.h);
"""))),
        Mod("mover", "Moving platform", 3, "Carrying the player along",
            "Add a platform that slides left and right and carries you when you stand on it.",
            "Move the platform first. If the player is standing on it, add the same amount to player.x.",
            """
stand();
const before = platforms.map((p) => p.x);
cc.frames(30);
const at = platforms.findIndex((p, i) => Math.abs(p.x - before[i]) > 3);
expect(at >= 0, 'I watched for half a second and no platform moved sideways.');
const p = platforms[at];
put(p.x + p.w / 2 - player.w / 2, p.y - player.h);
cc.frames(2);
expect(player.onGround, 'I could not stand on the moving platform.');
const offset = player.x - platforms[at].x;
let went = 0;
const x = platforms[at].x;
for (let i = 0; i < 240; i++) { cc.frames(1); went = Math.max(went, Math.abs(platforms[at].x - x)); }
expect(went > 5, 'The platform stopped.');
expect(Math.abs(player.x - platforms[at].x - offset) < 6 && Math.abs(player.y + player.h - platforms[at].y) < 2, 'The platform slid away from under the player.');
""",
            (after("let platforms = [", "  { x: 160, y: 150, w: 60, h: 12, vx: 40 },"),
             before("const feetBefore = player.y + player.h;", """
  for (const p of platforms) {
    if (!p.vx) continue;
    const riding = player.onGround && player.y + player.h === p.y &&
                   player.x < p.x + p.w && player.x + player.w > p.x;
    p.x += p.vx * dt;
    if (riding) player.x += p.vx * dt;
    if (p.x < 130) p.vx = 40;
    if (p.x > 230) p.vx = -40;
  }
"""))),
        Mod("level2", "Level two", 3, "Swapping the whole level",
            "The first flag takes you to a second level. The flag there wins the game.",
            "win() runs when you touch the flag. The first time, change platforms and goal instead of the state.",
            """
const shape = () => JSON.stringify(platforms.map((p) => [p.y, p.w]).sort());
stand();
const first = shape();
toGoal();
expect(state === 'playing', 'The first flag still ends the game.');
expect(shape() !== first, 'The platforms are the same after the first flag.');
cc.frames(30);
expect(player.y < 320, 'The player falls at the start of level two. Put a platform there.');
toGoal();
expect(state === 'won', 'The second flag did not win the game.');
cc.press('Enter'); cc.release('Enter');
cc.frames(2);
expect(shape() === first, 'Playing again should go back to level one.');
""",
            (after("let state = 'playing';", """
let level = 1;
const levelOne = { platforms, goal };
"""),
             before("state = 'won';", """
  if (level === 1) {
    level = 2;
    platforms = [
      { x: 0, y: 290, w: 90, h: 30 },
      { x: 140, y: 250, w: 50, h: 12 },
      { x: 240, y: 200, w: 40, h: 12 },
      { x: 330, y: 250, w: 40, h: 12 },
      { x: 420, y: 200, w: 60, h: 12 },
    ];
    goal = { x: 450, y: 168, w: 14, h: 32 };
    toStart();
    return;
  }
"""),
             after("state = 'playing';", "  level = 1;\n  platforms = levelOne.platforms;\n  goal = levelOne.goal;"))),
    ),
)
