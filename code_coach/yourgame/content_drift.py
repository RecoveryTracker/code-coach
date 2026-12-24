"""The Drift starter: a ship in space with no brakes, and rocks."""

from code_coach.yourgame import Mod, Starter, after, before, instead

CODE = """\
// ── Set up ──
const canvas = document.querySelector('canvas');
const ctx = canvas.getContext('2d');

const ship = { x: 240, y: 160, angle: 0, vx: 0, vy: 0, r: 10 };
const TURN = 4;
const THRUST = 160;
let rocks = [];
let score = 0;
let state = 'playing';

// ── Keys ──
const keys = new Set();
addEventListener('keydown', (e) => {
  keys.add(e.key);
  if (e.key === 'Enter' && state === 'over') restart();
});
addEventListener('keyup', (e) => keys.delete(e.key));

// ── Rules ──
function makeRock(x, y, r) {
  const heading = Math.random() * Math.PI * 2;
  const speed = 30 + Math.random() * 40;
  return { x, y, vx: Math.cos(heading) * speed, vy: Math.sin(heading) * speed, r };
}

function addRocks(count) {
  for (let i = 0; i < count; i++) {
    let x, y;
    do {
      x = Math.random() * canvas.width;
      y = Math.random() * canvas.height;
    } while (Math.hypot(x - ship.x, y - ship.y) < 120);
    rocks.push(makeRock(x, y, 28));
  }
}

function centreShip() {
  ship.x = 240;
  ship.y = 160;
  ship.vx = 0;
  ship.vy = 0;
}

function restart() {
  centreShip();
  rocks = [];
  addRocks(4);
  score = 0;
  state = 'playing';
}

function gameOver() {
  state = 'over';
}

function touching(a, b) {
  return Math.hypot(a.x - b.x, a.y - b.y) < a.r + b.r;
}

// Off one side, back on the other.
function wrap(thing) {
  thing.x = (thing.x + canvas.width) % canvas.width;
  thing.y = (thing.y + canvas.height) % canvas.height;
}

function update(dt) {
  if (state !== 'playing') return;

  if (keys.has('ArrowLeft')) ship.angle -= TURN * dt;
  if (keys.has('ArrowRight')) ship.angle += TURN * dt;
  if (keys.has('ArrowUp')) {
    ship.vx += Math.cos(ship.angle) * THRUST * dt;
    ship.vy += Math.sin(ship.angle) * THRUST * dt;
  }
  ship.x += ship.vx * dt;
  ship.y += ship.vy * dt;
  wrap(ship);

  for (const rock of rocks) {
    rock.x += rock.vx * dt;
    rock.y += rock.vy * dt;
    wrap(rock);
  }
  if (rocks.some((rock) => touching(ship, rock))) gameOver();

  score += dt;
}

// ── Picture ──
function drawShip() {
  ctx.save();
  ctx.translate(ship.x, ship.y);
  ctx.rotate(ship.angle);
  ctx.fillStyle = '#4fd1c5';
  ctx.beginPath();
  ctx.moveTo(14, 0);
  ctx.lineTo(-10, -9);
  ctx.lineTo(-10, 9);
  ctx.fill();
  ctx.restore();
}

function draw() {
  ctx.fillStyle = '#080b14';
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  ctx.fillStyle = '#718096';
  for (const rock of rocks) {
    ctx.beginPath();
    ctx.arc(rock.x, rock.y, rock.r, 0, Math.PI * 2);
    ctx.fill();
  }
  drawShip();

  ctx.fillStyle = 'white';
  ctx.font = '16px monospace';
  ctx.fillText(`Score: ${Math.floor(score)}`, 10, 22);
  if (state === 'over') ctx.fillText('Game over - press Enter', 130, 100);
}

// ── Every frame ──
restart();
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
get('ship'); get('rocks'); get('score'); get('state');
// The ship still, in the middle, facing right, and one rock parked far out of its way.
const park = () => {
  expect(rocks.length > 0, 'There are no rocks.');
  rocks.length = 1;
  Object.assign(rocks[0], { x: 20, y: 300, vx: 0, vy: 0, r: 10 });
  Object.assign(ship, { x: 240, y: 160, vx: 0, vy: 0, angle: 0 });
};
const speed = () => Math.hypot(ship.vx, ship.vy);
// Put a rock on the ship.
const hit = () => {
  park();
  Object.assign(rocks[0], { x: ship.x, y: ship.y });
  cc.frames(1);
};
const die = () => {
  for (let i = 0; i < 12 && state !== 'over'; i++) { hit(); if (state !== 'over') { park(); cc.frames(300); } }
  expect(state === 'over', 'Hitting rocks again and again should end the game.');
};
// Shoot a rock of radius r straight ahead. Gives back the rock.
const shoot = (r) => {
  park();
  cc.frames(90);
  park();
  const rock = { ...rocks[0], x: 340, y: 160, r };
  rocks.push(rock);
  cc.press(' ');
  for (let i = 0; i < 90 && rocks.includes(rock); i++) cc.frames(1);
  cc.release(' ');
  return rock;
};
"""

HEALTH = """
cc.frames(30);
for (const key of ['ArrowLeft', 'ArrowUp', 'ArrowRight', 'ArrowDown', ' ', 'Shift']) {
  cc.press(key); cc.frames(40); cc.release(key);
}
cc.frames(600);
cc.press('Enter'); cc.release('Enter');
cc.frames(60);
expect(cc.drawn().length > 1, 'Your game runs, but it draws nothing.');
"""

SCORE_TEXT = "ctx.fillText(`Score: ${Math.floor(score)}`, 10, 22);"

STARTER = Starter(
    id="drift", name="Drift", order=20, code=CODE, helpers=HELPERS, health=HEALTH,
    blurb="A ship in space. Nothing slows you down out here, so steer early and stay off the rocks.",
    controls="Left and right arrows turn, up pushes. Enter plays again.",
    names=("ship", "rocks", "score", "state"),
    mods=(
        Mod("flame", "Engine fire", 1, "Drawing only sometimes",
            "Draw a flame behind the ship while the up arrow is held.",
            "drawShip() already puts you at the ship, facing its way. Its tail is at x = -10.",
            """
park();
cc.frames(2);
const without = cc.drawn().length;
cc.press('ArrowUp');
cc.frames(2);
const withFire = cc.drawn().length;
cc.release('ArrowUp');
cc.frames(2);
expect(withFire > without, 'I held the up arrow and nothing extra was drawn.');
expect(cc.drawn().length === without, 'The flame stays on after the key is let go.');
""",
            (before("ctx.restore();", """
  if (keys.has('ArrowUp')) {
    ctx.fillStyle = 'orange';
    ctx.beginPath();
    ctx.moveTo(-10, -5);
    ctx.lineTo(-24, 0);
    ctx.lineTo(-10, 5);
    ctx.fill();
  }
"""),)),
        Mod("brakes", "Brakes", 1, "Shrinking a number",
            "Hold the down arrow to slow the ship to almost a stop.",
            "Speed is ship.vx and ship.vy. Multiply both by a little less than 1 each frame.",
            """
const after = (key) => {
  park();
  ship.vx = 150;
  if (key) cc.press(key);
  cc.frames(90);
  if (key) cc.release(key);
  return speed();
};
const coast = after('');
const braked = after('ArrowDown');
expect(braked < coast * 0.6, 'After a second and a half of braking the speed is ' + Math.round(braked) + '. Without braking it is ' + Math.round(coast) + '.');
""",
            (before("ship.x += ship.vx * dt;", """
  if (keys.has('ArrowDown')) {
    ship.vx *= 0.96;
    ship.vy *= 0.96;
  }
"""),)),
        Mod("drag", "Thick space", 1, "A little each frame",
            "With no keys held, the ship slowly loses speed by itself.",
            "The same trick as brakes, but always on and much gentler, like 0.99.",
            """
park();
ship.vx = 150;
cc.frames(120);
expect(speed() < 120, 'After 2 seconds of drifting, a speed of 150 is still ' + Math.round(speed()) + '.');
expect(speed() > 2, 'The ship stopped almost at once. Make it gentler.');
expect(ship.vx > 0, 'The ship turned around.');
""",
            (before("ship.x += ship.vx * dt;", "  ship.vx *= 0.99;\n  ship.vy *= 0.99;"),)),
        Mod("warp", "Warp", 2, "A random place",
            "Press Shift to jump to a random spot.",
            "Do it in the keydown listener, where e.key is 'Shift'. canvas.width and canvas.height give the range.",
            """
let jumps = 0;
const spots = new Set();
for (let i = 0; i < 6; i++) {
  park();
  const x = ship.x, y = ship.y;
  cc.press('Shift'); cc.release('Shift');
  if (Math.hypot(ship.x - x, ship.y - y) < 1) cc.frames(1);
  if (Math.hypot(ship.x - x, ship.y - y) > 20) jumps += 1;
  expect(ship.x >= 0 && ship.x <= 480 && ship.y >= 0 && ship.y <= 320, 'The ship jumped off the screen.');
  spots.add(Math.round(ship.x) + ',' + Math.round(ship.y));
  if (state === 'over') { cc.press('Enter'); cc.release('Enter'); }
}
expect(jumps >= 3, 'I pressed Shift 6 times and the ship jumped ' + jumps + ' times.');
expect(spots.size >= 3, 'It keeps jumping to the same spot.');
""",
            (after("if (e.key === 'Enter' && state === 'over') restart();", """
  if (e.key === 'Shift') {
    ship.x = Math.random() * canvas.width;
    ship.y = Math.random() * canvas.height;
  }
"""),)),
        Mod("best", "Best flight", 2, "Remembering between rounds",
            "Show the best score so far. It stays after you press Enter to play again.",
            "Keep a `best` that restart() does not touch. When the game ends, Math.max(best, score) picks the bigger.",
            """
score = 50;
die();
const end = String(Math.floor(score));
const again = () => { cc.press('Enter'); cc.release('Enter'); cc.frames(1); };
again();
expect(state === 'playing' && score < 1, 'Enter should start again with the score at 0.');
expect(cc.texts().some((t) => t.includes(end)), 'I ended on ' + end + ' and started again, and ' + end + ' is not on the screen.');
die();
again();
expect(cc.texts().some((t) => t.includes(end)), 'A worse second flight took the best score away.');
""",
            (after("let state = 'playing';", "let best = 0;"),
             after("state = 'over';", "  best = Math.max(best, score);"),
             after(SCORE_TEXT, "  ctx.fillText(`Best: ${Math.floor(best)}`, 370, 22);"))),
        Mod("blaster", "Blaster", 2, "Making things while the game runs",
            "Space fires `bullets` the way the ship points. They disappear after a while.",
            "A bullet starts at the ship. cos and sin of ship.angle give its direction, as they do for thrust.",
            """
get('bullets', 'Keep them in a top-level list called `bullets`.');
park();
cc.press(' '); cc.frames(1); cc.release(' ');
expect(bullets.length > 0, 'I pressed Space and `bullets` is empty.');
const x = bullets[0].x, y = bullets[0].y;
cc.frames(6);
expect(bullets.length > 0, 'The bullet was gone after a tenth of a second.');
expect(bullets[0].x > x + 10 && Math.abs(bullets[0].y - y) < 2, 'The ship faces right, but the bullet did not fly right.');
expect(cc.drawn().some((c) => Math.abs(c.args[0] - bullets[0].x) < 8 && Math.abs(c.args[1] - bullets[0].y) < 8), 'I can\\'t see the bullet on the screen.');
for (let i = 0; i < 10; i++) { park(); cc.frames(60); }
expect(bullets.length === 0, 'Old bullets never go away.');
ship.angle = Math.PI / 2;
cc.press(' '); cc.frames(1); cc.release(' ');
expect(bullets.length > 0, 'It only fired once.');
const y2 = bullets[0].y;
cc.frames(6);
expect(bullets.length > 0 && bullets[0].y > y2 + 10, 'The ship faces down, but the bullet did not fly down.');
""",
            (after("let state = 'playing';", "let bullets = [];"),
             after("if (e.key === 'Enter' && state === 'over') restart();", """
  if (e.key === ' ' && !e.repeat) {
    bullets.push({
      x: ship.x,
      y: ship.y,
      vx: Math.cos(ship.angle) * 300,
      vy: Math.sin(ship.angle) * 300,
      r: 3,
      life: 1,
    });
  }
"""),
             before("score += dt;", """
  for (const b of bullets) {
    b.x += b.vx * dt;
    b.y += b.vy * dt;
    b.life -= dt;
  }
  bullets = bullets.filter((b) => b.life > 0);
"""),
             before("ctx.fillStyle = 'white';", """
  ctx.fillStyle = 'gold';
  for (const b of bullets) ctx.fillRect(b.x - 2, b.y - 2, 4, 4);
"""))),
        Mod("smash", "Rock breaker", 2, "Two lists that meet",
            "A bullet that hits a rock removes the rock and scores 10.",
            "For each bullet, look for a rock it touches. Take that rock out of the list, and end the bullet too.",
            """
park();
const had = score;
const rock = shoot(28);
expect(!rocks.includes(rock), 'I shot a rock and it is still there.');
expect(score >= had + 9.9, 'I shot a rock and the score did not go up by 10.');
""",
            (after("bullets = bullets.filter((b) => b.life > 0);", """
  for (const b of bullets) {
    const rock = rocks.find((r) => touching(b, r));
    if (!rock) continue;
    b.life = 0;
    rocks = rocks.filter((r) => r !== rock);
    score += 10;
  }
"""),), needs=("blaster",)),
        Mod("split", "Breaking up", 3, "Things that make more things",
            "A big rock (r over 20) breaks into two smaller ones when shot. A small one just goes.",
            "Where the rock is removed, add two with makeRock at the same place, using half its r.",
            """
const big = shoot(28);
expect(!rocks.includes(big), 'I shot a big rock and it is still there.');
const parts = rocks.filter((r) => r.r < 28 && Math.hypot(r.x - big.x, r.y - big.y) < 30);
expect(parts.length === 2, 'A big rock broke into ' + parts.length + ' smaller ones, not 2.');
expect(parts[0] !== parts[1], 'Both pieces are the same rock. Make each one separately.');
const small = shoot(12);
expect(!rocks.includes(small), 'I shot a small rock and it is still there.');
expect(!rocks.some((r) => r.r < 12 && r !== rocks[0] && Math.hypot(r.x - small.x, r.y - small.y) < 30), 'A small rock should just go.');
""",
            (after("rocks = rocks.filter((r) => r !== rock);", """
    if (rock.r > 20) {
      rocks.push(makeRock(rock.x, rock.y, rock.r / 2));
      rocks.push(makeRock(rock.x, rock.y, rock.r / 2));
    }
"""),), needs=("smash",)),
        Mod("lives", "Three ships", 3, "A timer that protects you",
            "Start with 3 `lives`. A crash costs one and puts you back in the middle, safe for 2 seconds.",
            "Keep a `safe` time that counts down. Only a crash with safe at 0 costs a life.",
            """
get('lives', 'Keep the count in a top-level `lives`.');
expect(lives === 3, 'lives starts at ' + lives + ', not 3.');
park();
ship.x = 100;
Object.assign(rocks[0], { x: 100, y: 160 });
cc.frames(1);
expect(state !== 'over', 'The game ended with lives left.');
expect(lives === 2, 'After a crash, lives is ' + lives + ', not 2.');
expect(Math.hypot(ship.x - 240, ship.y - 160) < 5, 'After a crash the ship should be back in the middle.');
hit();
cc.frames(20);
expect(lives === 2, 'A crash right after coming back should not cost a life.');
park(); cc.frames(200);
hit();
expect(lives === 1, 'Three seconds later the ship is still safe.');
park(); cc.frames(200);
hit();
expect(state === 'over', 'The third crash should end the game.');
cc.press('Enter'); cc.release('Enter');
expect(lives === 3, 'Playing again should give you 3 lives back.');
""",
            (after("let state = 'playing';", "let lives = 3;\nlet safe = 0;"),
             after("state = 'playing';", "  lives = 3;\n  safe = 0;"),
             instead("if (rocks.some((rock) => touching(ship, rock))) gameOver();", """
  safe = Math.max(0, safe - dt);
  if (safe === 0 && rocks.some((rock) => touching(ship, rock))) {
    lives -= 1;
    safe = 2;
    centreShip();
    if (lives === 0) gameOver();
  }
"""),
             after(SCORE_TEXT, "  ctx.fillText(`Lives: ${lives}`, 10, 44);"))),
        Mod("waves", "Waves", 3, "Rounds that get harder",
            "When the last rock is gone, a new wave comes with one rock more than the wave before.",
            "Look for rocks.length === 0 in update(). addRocks(count) keeps them away from the ship for you.",
            """
Object.assign(ship, { x: 240, y: 160, vx: 0, vy: 0 });
const next = () => { rocks.length = 0; cc.frames(180); return rocks.length; };
const first = next();
expect(first > 0, 'I cleared every rock and no more came in 3 seconds.');
expect(state === 'playing', 'The new rocks landed on the ship.');
Object.assign(ship, { x: 240, y: 160, vx: 0, vy: 0 });
const second = next();
expect(second === first + 1, 'One wave had ' + first + ' rocks and the next had ' + second + '.');
""",
            (after("let state = 'playing';", "let wave = 4;"),
             after("state = 'playing';", "  wave = 4;"),
             before("score += dt;", """
  if (rocks.length === 0) {
    wave += 1;
    addRocks(wave);
  }
"""))),
    ),
)
