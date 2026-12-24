"""The Dodge starter: things fall, you get out of the way."""

from code_coach.yourgame import Mod, Starter, after, before, instead

CODE = """\
// ── Set up ──
const canvas = document.querySelector('canvas');
const ctx = canvas.getContext('2d');

const player = { x: 224, y: 260, size: 32, speed: 240 };
let enemies = [];
let spawnTimer = 0;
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
function restart() {
  player.x = 224;
  enemies = [];
  spawnTimer = 0;
  score = 0;
  state = 'playing';
}

function gameOver() {
  state = 'over';
}

function spawn() {
  const size = 24;
  const speed = 150;
  enemies.push({ x: Math.random() * (canvas.width - size), y: -size, size, speed });
}

function touching(a, b) {
  return a.x < b.x + b.size && b.x < a.x + a.size &&
         a.y < b.y + b.size && b.y < a.y + a.size;
}

function update(dt) {
  if (state !== 'playing') return;

  if (keys.has('ArrowLeft')) player.x -= player.speed * dt;
  if (keys.has('ArrowRight')) player.x += player.speed * dt;
  player.x = Math.max(0, Math.min(canvas.width - player.size, player.x));

  spawnTimer += dt;
  if (spawnTimer >= 0.8) {
    spawnTimer = 0;
    spawn();
  }

  for (const e of enemies) {
    e.y += e.speed * dt;
  }
  enemies = enemies.filter((e) => e.y < canvas.height);
  if (enemies.some((e) => touching(player, e))) gameOver();

  score += dt;
}

// ── Picture ──
function draw() {
  ctx.fillStyle = '#10141f';
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  ctx.fillStyle = '#4fd1c5';
  ctx.fillRect(player.x, player.y, player.size, player.size);

  ctx.fillStyle = '#f56565';
  for (const e of enemies) ctx.fillRect(e.x, e.y, e.size, e.size);

  ctx.fillStyle = 'white';
  ctx.font = '16px monospace';
  ctx.fillText(`Score: ${Math.floor(score)}`, 10, 22);
  if (state === 'over') ctx.fillText('Game over - press Enter', 130, 150);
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
get('player'); get('enemies'); get('score'); get('state');
// n frames in which nothing falls on the player
const calm = (n) => { for (let i = 0; i < n; i++) { enemies.length = 0; cc.frames(1); } };
// n fallen things, each watched for `frames` frames near the top
const watch = (n, frames) => {
  const seen = [];
  enemies.length = 0;
  for (let i = 0; i < 4000 && seen.length < n; i++) {
    cc.frames(1);
    if (!enemies.length) continue;
    const a = { ...enemies[0] };
    let side = 0;
    for (let f = 0; f < frames; f++) {
      cc.frames(1);
      if (!enemies.length) break;
      side = Math.max(side, Math.abs(enemies[0].x - a.x));
    }
    if (enemies.length) seen.push({ size: a.size, side, speed: (enemies[0].y - a.y) / (frames / 60) });
    enemies.length = 0;
  }
  expect(seen.length === n, 'Nothing is falling any more.');
  return seen;
};
const middle = (list) => list.reduce((a, b) => a + b, 0) / list.length;
// drop one thing right on the player
const hit = () => {
  for (let i = 0; i < 600 && !enemies.length; i++) cc.frames(1);
  expect(enemies.length > 0, 'Nothing is falling any more.');
  enemies.length = 1;
  enemies[0].x = player.x;
  enemies[0].y = player.y;
  cc.frames(1);
};
const die = () => {
  for (let i = 0; i < 12 && state !== 'over'; i++) { hit(); if (state !== 'over') calm(240); }
  expect(state === 'over', 'Being hit again and again should end the game.');
};
"""

HEALTH = """
cc.frames(30);
for (const key of ['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', ' ']) {
  cc.press(key); cc.frames(40); cc.release(key);
}
cc.frames(600);
cc.press('Enter'); cc.release('Enter');
cc.frames(60);
expect(cc.drawn().length > 1, 'Your game runs, but it draws nothing.');
"""

SCORE_TEXT = "ctx.fillText(`Score: ${Math.floor(score)}`, 10, 22);"

STARTER = Starter(
    id="dodge", name="Dodge", order=10, code=CODE, helpers=HELPERS, health=HEALTH,
    blurb="Things fall and you get out of the way. The shortest code, so it's the easiest to start with.",
    controls="Left and right arrows. Enter plays again.",
    names=("player", "enemies", "score", "state"),
    mods=(
        Mod("colour", "New paint", 1, "Changing a value",
            "Draw your player in a colour of your own.",
            "The colour is set on the line just before the player is drawn. Any CSS colour name works.",
            """
cc.frames(1);
const mine = cc.drawn().filter((c) => (c.name === 'fillRect' || c.name === 'arc') &&
  Math.abs(c.args[0] - player.x) <= player.size && Math.abs(c.args[1] - player.y) <= player.size);
expect(mine.length > 0, 'I can\\'t see anything drawn where the player is.');
expect(mine.every((c) => c.fill !== '#4fd1c5'), 'The player is still its old colour.');
""",
            (instead("ctx.fillStyle = '#4fd1c5';", "  ctx.fillStyle = 'gold';"),)),
        Mod("sizes", "All sizes", 1, "Random numbers",
            "Make falling things come in different sizes, some small and some big.",
            "Math.random() gives a number from 0 up to 1. Multiply it for a range, then add the smallest size.",
            """
const sizes = watch(12, 3).map((e) => Math.round(e.size));
expect(new Set(sizes).size >= 3, 'I watched 12 things fall and saw ' + new Set(sizes).size + ' different size(s).');
""",
            (instead("const size = 24;", "  const size = 14 + Math.random() * 30;"),)),
        Mod("updown", "Room to move", 1, "Keys and limits",
            "Let the up and down arrows move the player too, without leaving the screen.",
            "Copy how left and right work, with y instead of x. The limit uses canvas.height.",
            """
const y = player.y;
const hold = (key, n) => { cc.press(key); calm(n); cc.release(key); };
hold('ArrowUp', 20);
expect(player.y < y - 20, 'I held the up arrow and the player did not go up.');
hold('ArrowUp', 200);
expect(player.y >= 0, 'Holding up takes the player off the top.');
const top = player.y;
hold('ArrowDown', 20);
expect(player.y > top + 20, 'I held the down arrow and the player did not go down.');
hold('ArrowDown', 200);
expect(player.y + player.size <= 320.5, 'Holding down takes the player off the bottom.');
""",
            (after("if (keys.has('ArrowRight')) player.x += player.speed * dt;", """
  if (keys.has('ArrowUp')) player.y -= player.speed * dt;
  if (keys.has('ArrowDown')) player.y += player.speed * dt;
  player.y = Math.max(0, Math.min(canvas.height - player.size, player.y));
"""),)),
        Mod("faster", "It speeds up", 1, "Using one value to change another",
            "The higher the score, the faster new things fall.",
            "`speed` is picked in spawn(). Add something that grows with score.",
            """
score = 0;
const slow = middle(watch(8, 6).map((e) => e.speed));
score = 60;
const fast = middle(watch(8, 6).map((e) => e.speed));
expect(fast > slow * 1.2, 'At score 0 things fall at about ' + Math.round(slow) + ', and at score 60 about ' + Math.round(fast) + '.');
""",
            (instead("const speed = 150;", "  const speed = 150 + score * 3;"),)),
        Mod("pause", "Time out", 2, "On and off with true and false",
            "Press p to pause the game, and p again to carry on.",
            "Keep a `paused` that starts false. `paused = !paused` flips it, and update() can return early.",
            """
for (let i = 0; i < 600 && !enemies.length; i++) cc.frames(1);
cc.frames(2);
cc.press('p'); cc.release('p');
cc.frames(1);
const y = enemies[0].y;
cc.frames(30);
expect(enemies[0].y === y, 'I pressed p and things kept falling.');
cc.press('p'); cc.release('p');
cc.frames(10);
expect(enemies[0].y > y, 'I pressed p a second time and the game stayed paused.');
""",
            (after("let state = 'playing';", "let paused = false;"),
             after("if (e.key === 'Enter' && state === 'over') restart();", "  if (e.key === 'p') paused = !paused;"),
             after("if (state !== 'playing') return;", "  if (paused) return;"))),
        Mod("zigzag", "Zigzag", 2, "Moving two ways at once",
            "Make falling things sway from side to side on the way down.",
            "Change e.x in the same loop that changes e.y. Math.sin(e.y / 25) swings between -1 and 1 as it falls.",
            """
const swayed = watch(12, 40).filter((e) => e.side > 5).length;
expect(swayed >= 4, 'I watched 12 things fall and ' + swayed + ' of them moved sideways.');
""",
            (after("for (const e of enemies) {", "    e.x += Math.sin(e.y / 25) * 90 * dt;"),)),
        Mod("slowmo", "Slow motion", 2, "Changing how fast time passes",
            "While Space is held, everything falls at half speed. You still move at full speed.",
            "Use a smaller dt for the falling, but leave the player's dt alone.",
            """
const speed = (list) => middle(list.map((e) => e.speed));
score = 0;
const normal = speed(watch(6, 6));
score = 0;
cc.press(' ');
const slow = speed(watch(6, 6));
expect(slow > 0 && slow < normal * 0.75, 'Holding Space, things fall at ' + Math.round(slow) + ' instead of ' + Math.round(normal) + '.');
player.x = 100;
cc.press('ArrowRight'); calm(20); cc.release('ArrowRight');
expect(player.x > 100 + player.speed / 3 * 0.8, 'The player got slower too.');
""",
            (instead("e.y += e.speed * dt;", "    e.y += e.speed * (keys.has(' ') ? dt / 2 : dt);"),)),
        Mod("best", "High score", 2, "Remembering between rounds",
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
expect(cc.texts().some((t) => t.includes(end)), 'A worse second game took the best score away.');
""",
            (after("let state = 'playing';", "let best = 0;"),
             after("state = 'over';", "  best = Math.max(best, score);"),
             after(SCORE_TEXT, "  ctx.fillText(`Best: ${Math.floor(best)}`, 370, 22);"))),
        Mod("lives", "Three lives", 3, "Counting down",
            "Start with 3 `lives`. Being hit costs one and removes what hit you. At 0 the game is over.",
            "enemies.find(...) gives you the one that hit. Take it out of the list, or it hits again next frame.",
            """
get('lives', 'Keep the count in a top-level `lives`.');
expect(lives === 3, 'lives starts at ' + lives + ', not 3.');
for (const left of [2, 1]) {
  hit();
  expect(state !== 'over', 'The game ended with lives left.');
  expect(lives === left, 'After a hit, lives is ' + lives + ', not ' + left + '.');
  cc.frames(5);
  expect(lives === left, 'One hit took more than one life.');
  calm(240);
}
hit();
expect(state === 'over', 'The third hit should end the game.');
cc.press('Enter'); cc.release('Enter');
expect(lives === 3, 'Playing again should give you 3 lives back.');
""",
            (after("let state = 'playing';", "let lives = 3;"),
             after("state = 'playing';", "  lives = 3;"),
             instead("if (enemies.some((e) => touching(player, e))) gameOver();", """
  const hit = enemies.find((e) => touching(player, e));
  if (hit) {
    enemies = enemies.filter((e) => e !== hit);
    lives -= 1;
    if (lives === 0) gameOver();
  }
"""),
             after(SCORE_TEXT, "  ctx.fillText(`Lives: ${lives}`, 10, 44);"))),
        Mod("coins", "Falling gold", 3, "A second list of things",
            "Drop `coins` to catch. Each one is worth 5 points and disappears when you touch it.",
            "Coins need what enemies have: a list, a timer, a loop that moves them, and a line that draws them.",
            """
get('coins', 'Keep them in a top-level list called `coins`.');
for (let i = 0; i < 1200 && !coins.length; i++) calm(1);
expect(coins.length > 0, 'I waited 20 seconds and no coin fell.');
const y = coins[0].y;
calm(5);
expect(coins.length > 0 && coins[0].y > y, 'The coin is not falling.');
const coin = coins[0];
coin.x = player.x;
coin.y = player.y;
const had = score;
calm(2);
expect(score >= had + 4.9, 'I touched a coin and the score did not go up by 5.');
expect(!coins.includes(coin), 'The coin is still there after I caught it.');
""",
            (after("let state = 'playing';", "let coins = [];\nlet coinTimer = 0;"),
             after("state = 'playing';", "  coins = [];"),
             before("score += dt;", """
  coinTimer += dt;
  if (coinTimer >= 2) {
    coinTimer = 0;
    coins.push({ x: Math.random() * (canvas.width - 16), y: -16, size: 16 });
  }
  for (const c of coins) {
    c.y += 120 * dt;
    if (touching(player, c)) {
      c.caught = true;
      score += 5;
    }
  }
  coins = coins.filter((c) => !c.caught && c.y < canvas.height);
"""),
             before("ctx.fillStyle = 'white';", """
  ctx.fillStyle = 'gold';
  for (const c of coins) ctx.fillRect(c.x, c.y, c.size, c.size);
"""))),
    ),
)
