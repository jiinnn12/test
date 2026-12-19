import streamlit as st
import streamlit.components.v1 as components
import base64
import os

st.set_page_config(page_title="VALORANT: BUSAN 2D (HARBOR)", layout="wide")

# ==========================================
# 스타일 폴더 안의 이미지를 게임에 쓸 수 있게 변환하는 함수
# ==========================================
def img_to_base64(path):
    if os.path.exists(path):
        with open(path, "rb") as f:
            encoded = base64.b64encode(f.read()).decode("utf-8")
        ext = path.split(".")[-1].lower()
        if ext == "jpg":
            ext = "jpeg"
        return f"data:image/{ext};base64,{encoded}"
    return ""

# 여기서 파일 이름만 네가 올린 실제 파일 이름으로 맞춰줘!
BG_IMG_DATA = img_to_base64("style/busan_bg.png")
HARBOR_IMG_DATA = img_to_base64("style/harbor.png")

st.markdown(f"""
    <style>
        /* Streamlit 전체 바깥 여백 배경화면 */
        .stApp {{
            background-image: linear-gradient(rgba(15, 25, 35, 0.55), rgba(15, 25, 35, 0.55)), url("{BG_IMG_DATA}");
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }}
        .block-container {{ padding-top: 1.5rem; padding-bottom: 1rem; }}
        header {{ visibility: hidden; }}
    </style>
""", unsafe_allow_html=True)

st.title("VALORANT : BUSAN (Harbor Edition)")
st.caption("이동: WASD | 조준·사격: 좌클릭 | 스파이크 설치(퀴즈): A/B 구역에서 F | 재장전: R | 해만(물 방패): Q | 만조(물 장벽): E")

game_html = f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; user-select: none; }}
  body {{
    margin: 0;
    background: #0f1923;
    display: flex;
    flex-direction: column;
    align-items: center;
    font-family: 'Segoe UI', sans-serif;
    color: #ece8e1;
  }}
  #hud {{
    width: 900px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 16px;
    background: #1b2733;
    border-bottom: 2px solid #06b6d4;
    font-weight: bold;
    font-size: 13.5px;
  }}
  .badge {{
    background: #06b6d4;
    color: #0f1923;
    padding: 2px 8px;
    border-radius: 3px;
    margin-right: 6px;
  }}
  #timer {{
    font-size: 20px;
    color: #ff4655;
    letter-spacing: 1px;
  }}
  canvas {{
    background: #12212e;
    border: 2px solid #2b3e50;
    cursor: crosshair;
    display: block;
  }}
  #controls {{
    width: 900px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 4px;
    font-size: 13px;
    color: #9bb1c9;
  }}
  button {{
    background: #06b6d4;
    color: #0f1923;
    border: none;
    padding: 6px 14px;
    border-radius: 4px;
    font-weight: bold;
    cursor: pointer;
  }}
  button:hover {{ background: #22d3ee; }}
  #quizModal {{
    display: none;
    position: fixed;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    background: #1b2733;
    border: 2px solid #06b6d4;
    border-radius: 10px;
    padding: 20px;
    width: 420px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.75);
    z-index: 999;
    text-align: center;
  }}
  #quizOptions {{
    display: flex;
    flex-direction: column;
    gap: 8px;
  }}
</style>
</head>
<body>

<div id="hud">
  <div>
    <span class="badge">HARBOR</span>
    HP: <span id="hp">100</span> |
    탄약: <span id="ammo">25</span>/25 |
    Q방패: <span id="qStat">준비</span> |
    E장벽: <span id="eStat">준비</span>
  </div>
  <div id="timer">00:45</div>
  <div>남은 적: <span id="enemiesLeft">4</span> | 라운드: <span id="score">0 - 0</span></div>
</div>

<canvas id="game" width="900" height="540"></canvas>

<div id="quizModal">
  <h3 style="margin-top:0; color:#22d3ee;">💣 스파이크 설치 인증 (부산 퀴즈)</h3>
  <p id="quizQuestion" style="font-size:15px; line-height:1.5; margin-bottom:14px;"></p>
  <div id="quizOptions"></div>
  <p id="quizHint" style="font-size:12.5px; color:#facc15; margin-top:12px; min-height:18px;"></p>
</div>

<div id="controls">
  <span id="statusMsg">A 또는 B 사이트에서 F키를 눌러 부산 퀴즈를 풀고 스파이크를 설치하세요!</span>
  <button onclick="resetRound()">새 라운드 시작</button>
</div>

<script>
// ==========================================
// 교육과 친구가 문제/힌트를 자유롭게 추가·수정하는 곳!
// ==========================================
const BUSAN_QUIZZES = [
  {{
    q: "2026년 9월, 발로란트 VCT 퍼시픽 결승전이 열린 부산의 체육관은?",
    options: ["사직실내체육관", "장충체육관", "잠실실내체육관", "고척스카이돔"],
    answer: 0,
    hint: "힌트: 부산의 대표 야구장(사직야구장) 바로 옆에 있어요!"
  }},
  {{
    q: "알록달록한 집들과 좁은 골목길로 유명해 '한국의 마추픽추'라 불리는 부산의 마을은?",
    options: ["감천문화마을", "전주한옥마을", "안동하회마을", "북촌한옥마을"],
    answer: 0,
    hint: "힌트: 부산 사하구에 위치해 있고, 어린왕자 포토존이 유명해요."
  }},
  {{
    q: "부산 광안리 해수욕장 앞바다를 가로지르는 대표적인 현수교의 이름은?",
    options: ["광안대교", "마포대교", "반포대교", "인천대교"],
    answer: 0,
    hint: "힌트: 밤마다 화려한 조명이 켜지고 드론쇼와 함께 보는 다리예요!"
  }}
];

const BG_IMG_URL = "{BG_IMG_DATA}";
const HARBOR_IMG_URL = "{HARBOR_IMG_DATA}";

const bgImg = new Image();
let bgLoaded = false;
if (BG_IMG_URL) {{
  bgImg.onload = () => bgLoaded = true;
  bgImg.src = BG_IMG_URL;
}}

const harborImg = new Image();
let harborLoaded = false;
if (HARBOR_IMG_URL) {{
  harborImg.onload = () => harborLoaded = true;
  harborImg.src = HARBOR_IMG_URL;
}}

const canvas = document.getElementById('game');
const ctx = canvas.getContext('2d');
const W = canvas.width;
const H = canvas.height;

const walls = [
  {{x: 180, y: 120, w: 90, h: 120, color: '#3b82f6'}},
  {{x: 180, y: 310, w: 90, h: 110, color: '#f59e0b'}},
  {{x: 390, y: 200, w: 120, h: 140, color: '#10b981'}},
  {{x: 610, y: 90, w: 80, h: 120, color: '#ec4899'}},
  {{x: 610, y: 330, w: 80, h: 120, color: '#6366f1'}},
  {{x: 410, y: 40, w: 80, h: 60, color: '#0ea5e9'}},
  {{x: 410, y: 440, w: 80, h: 60, color: '#f97316'}},
];

const sites = [
  {{name: 'A', x: 740, y: 110, r: 65}},
  {{name: 'B', x: 740, y: 420, r: 65}}
];

let keys = {{}};
let mouse = {{x: W/2, y: H/2}};
let player, enemies, bullets, spike, items, cove, waterWall;
let gameState, winCount = 0, loseCount = 0;
let roundTime = 45;
let lastTime = performance.now();

let quizOpen = false;
let currentQuiz = null;
let targetSiteName = '';

function initGame() {{
  player = {{
    x: 80, y: H/2, r: 16, speed: 195, hp: 100,
    angle: 0, ammo: 25, maxAmmo: 25, reloadTimer: 0,
    qCooldown: 0, eCooldown: 0
  }};
  bullets = [];
  cove = {{ active: false, x: 0, y: 0, r: 52, timer: 0 }};
  waterWall = {{ active: false, x1: 0, y1: 0, x2: 0, y2: 0, timer: 0 }};
  items = [
    {{ x: 325, y: 270, type: 'heal', active: true }},
    {{ x: 545, y: 65, type: 'ammo', active: true }},
    {{ x: 545, y: 475, type: 'heal', active: true }}
  ];
  spike = {{
    planted: false, x: 0, y: 0,
    detonateTimer: 10.0, siteName: ''
  }};
  enemies = [
    {{x: 560, y: 160, r: 14, hp: 60, shootTimer: 1.2, alive: true}},
    {{x: 560, y: 390, r: 14, hp: 60, shootTimer: 1.5, alive: true}},
    {{x: 780, y: 120, r: 14, hp: 80, shootTimer: 1.0, alive: true}},
    {{x: 780, y: 420, r: 14, hp: 80, shootTimer: 1.8, alive: true}}
  ];
  roundTime = 45;
  gameState = 'playing';
  quizOpen = false;
  document.getElementById('quizModal').style.display = 'none';
  document.getElementById('statusMsg').textContent = 'A 또는 B 사이트에서 F키를 눌러 부산 퀴즈를 풀고 스파이크를 설치하세요!';
}}

function resetRound() {{ initGame(); }}

function openQuiz(siteName) {{
  quizOpen = true;
  targetSiteName = siteName;
  currentQuiz = BUSAN_QUIZZES[Math.floor(Math.random() * BUSAN_QUIZZES.length)];

  document.getElementById('quizQuestion').textContent = currentQuiz.q;
  document.getElementById('quizHint').textContent = '';

  const optDiv = document.getElementById('quizOptions');
  optDiv.innerHTML = '';

  currentQuiz.options.forEach((opt, idx) => {{
    const btn = document.createElement('button');
    btn.textContent = opt;
    btn.style.width = '100%';
    btn.style.padding = '8px';
    btn.onclick = () => checkQuizAnswer(idx);
    optDiv.appendChild(btn);
  }});

  document.getElementById('quizModal').style.display = 'block';
}}

function checkQuizAnswer(selectedIdx) {{
  if (selectedIdx === currentQuiz.answer) {{
    document.getElementById('quizModal').style.display = 'none';
    quizOpen = false;
    spike.planted = true;
    spike.x = player.x;
    spike.y = player.y;
    spike.siteName = targetSiteName;
    document.getElementById('statusMsg').textContent = `정답! ${{targetSiteName}} 사이트에 스파이크 설치 완료! 폭발까지 버티세요!`;
  }} else {{
    document.getElementById('quizHint').textContent = currentQuiz.hint;
  }}
}}

function circleRectCollide(cx, cy, cr, rx, ry, rw, rh) {{
  let testX = Math.max(rx, Math.min(cx, rx + rw));
  let testY = Math.max(ry, Math.min(cy, ry + rh));
  let dx = cx - testX, dy = cy - testY;
  return (dx * dx + dy * dy) < (cr * cr);
}}

function distToSegment(px, py, x1, y1, x2, y2) {{
  let l2 = (x2 - x1)**2 + (y2 - y1)**2;
  if (l2 === 0) return Math.hypot(px - x1, py - y1);
  let t = Math.max(0, Math.min(1, ((px - x1) * (x2 - x1) + (py - y1) * (y2 - y1)) / l2));
  return Math.hypot(px - (x1 + t * (x2 - x1)), py - (y1 + t * (y2 - y1)));
}}

function resolveWalls(ent) {{
  ent.x = Math.max(ent.r, Math.min(W - ent.r, ent.x));
  ent.y = Math.max(ent.r, Math.min(H - ent.r, ent.y));
  for (let w of walls) {{
    if (circleRectCollide(ent.x, ent.y, ent.r, w.x, w.y, w.w, w.h)) {{
      let cx = w.x + w.w / 2, cy = w.y + w.h / 2;
      let ox = (ent.r + w.w / 2) - Math.abs(ent.x - cx);
      let oy = (ent.r + w.h / 2) - Math.abs(ent.y - cy);
      if (ox < oy) ent.x += ent.x < cx ? -ox : ox;
      else ent.y += ent.y < cy ? -oy : oy;
    }}
  }}
}}

window.addEventListener('keydown', e => {{
  keys[e.code] = true;
  if (gameState !== 'playing' || quizOpen) return;
  if (e.code === 'KeyR' && player.reloadTimer <= 0 && player.ammo < player.maxAmmo) player.reloadTimer = 1.0;
  if (e.code === 'KeyQ' && player.qCooldown <= 0) {{
    cove = {{ active: true, x: player.x, y: player.y, r: 52, timer: 4.5 }};
    player.qCooldown = 8.0;
  }}
  if (e.code === 'KeyE' && player.eCooldown <= 0) {{
    waterWall = {{
      active: true,
      x1: player.x + Math.cos(player.angle) * 20,
      y1: player.y + Math.sin(player.angle) * 20,
      x2: player.x + Math.cos(player.angle) * 230,
      y2: player.y + Math.sin(player.angle) * 230,
      timer: 6.0
    }};
    player.eCooldown = 10.0;
  }}
}});

window.addEventListener('keyup', e => keys[e.code] = false);
canvas.addEventListener('mousemove', e => {{
  const rect = canvas.getBoundingClientRect();
  mouse.x = e.clientX - rect.left;
  mouse.y = e.clientY - rect.top;
}});
canvas.addEventListener('mousedown', () => {{
  if (gameState !== 'playing' || quizOpen) return;
  if (player.ammo > 0 && player.reloadTimer <= 0) {{
    shoot(player.x, player.y, player.angle, 'player', 680, 30);
    player.ammo--;
  }}
}});

function shoot(x, y, angle, owner, speed, dmg) {{
  bullets.push({{
    x: x + Math.cos(angle) * 18,
    y: y + Math.sin(angle) * 18,
    vx: Math.cos(angle) * speed,
    vy: Math.sin(angle) * speed,
    owner, dmg
  }});
}}

function endRound(win, msg) {{
  gameState = win ? 'win' : 'lose';
  if (win) winCount++; else loseCount++;
  document.getElementById('score').textContent = `${{winCount}} - ${{loseCount}}`;
  document.getElementById('statusMsg').textContent = msg;
}}

function update(dt) {{
  if (gameState !== 'playing' || quizOpen) return;

  if (!spike.planted) {{
    roundTime -= dt;
    if (roundTime <= 0) endRound(false, '시간 초과! 패배!');
  }} else {{
    spike.detonateTimer -= dt;
    if (spike.detonateTimer <= 0) endRound(true, '스파이크 폭발 성공! 승리!');
  }}

  if (player.reloadTimer > 0) {{
    player.reloadTimer -= dt;
    if (player.reloadTimer <= 0) player.ammo = player.maxAmmo;
  }}
  if (player.qCooldown > 0) player.qCooldown -= dt;
  if (player.eCooldown > 0) player.eCooldown -= dt;
  if (cove.active && (cove.timer -= dt) <= 0) cove.active = false;
  if (waterWall.active && (waterWall.timer -= dt) <= 0) waterWall.active = false;

  let dx = 0, dy = 0;
  if (keys['KeyW']) dy -= 1;
  if (keys['KeyS']) dy += 1;
  if (keys['KeyA']) dx -= 1;
  if (keys['KeyD']) dx += 1;
  if (dx || dy) {{
    let len = Math.hypot(dx, dy);
    player.x += (dx / len) * player.speed * dt;
    player.y += (dy / len) * player.speed * dt;
  }}
  resolveWalls(player);
  player.angle = Math.atan2(mouse.y - player.y, mouse.x - player.x);

  for (let item of items) {{
    if (item.active && Math.hypot(player.x - item.x, player.y - item.y) < player.r + 14) {{
      if (item.type === 'heal') player.hp = Math.min(100, player.hp + 40);
      if (item.type === 'ammo') {{ player.ammo = player.maxAmmo; player.reloadTimer = 0; }}
      item.active = false;
    }}
  }}

  // A/B 사이트에서 F키 누르면 부산 퀴즈 팝업 오픈!
  if (!spike.planted && !quizOpen) {{
    let inSite = sites.find(s => Math.hypot(player.x - s.x, player.y - s.y) < s.r);
    if (inSite && keys['KeyF']) {{
      keys['KeyF'] = false;
      openQuiz(inSite.name);
    }}
  }}

  let aliveEnemies = 0;
  for (let e of enemies) {{
    if (!e.alive) continue;
    aliveEnemies++;
    let dist = Math.hypot(player.x - e.x, player.y - e.y);
    let ang = Math.atan2(player.y - e.y, player.x - e.x);
    if (dist < 390 && (e.shootTimer -= dt) <= 0) {{
      shoot(e.x, e.y, ang + (Math.random() - 0.5) * 0.14, 'enemy', 430, 12);
      e.shootTimer = 1.0 + Math.random() * 0.8;
    }}
  }}
  if (aliveEnemies === 0) endRound(true, '적 전원 처치! 승리!');

  for (let i = bullets.length - 1; i >= 0; i--) {{
    let b = bullets[i];
    b.x += b.vx * dt; b.y += b.vy * dt;

    if (b.x < 0 || b.x > W || b.y < 0 || b.y > H ||
        walls.some(w => b.x > w.x && b.x < w.x + w.w && b.y > w.y && b.y < w.y + w.h)) {{
      bullets.splice(i, 1); continue;
    }}

    if (b.owner === 'enemy') {{
      if ((cove.active && Math.hypot(b.x - cove.x, b.y - cove.y) < cove.r) ||
          (waterWall.active && distToSegment(b.x, b.y, waterWall.x1, waterWall.y1, waterWall.x2, waterWall.y2) < 10)) {{
        bullets.splice(i, 1); continue;
      }}
      if (Math.hypot(b.x - player.x, b.y - player.y) < player.r + 2) {{
        player.hp -= b.dmg; bullets.splice(i, 1);
        if (player.hp <= 0) {{ player.hp = 0; endRound(false, '적의 사격에 쓰러졌습니다! 패배!'); }}
      }}
    }} else {{
      let hit = false;
      for (let e of enemies) {{
        if (e.alive && Math.hypot(b.x - e.x, b.y - e.y) < e.r + 3) {{
          e.hp -= b.dmg;
          if (e.hp <= 0) e.alive = false;
          hit = true; break;
        }}
      }}
      if (hit) bullets.splice(i, 1);
    }}
  }}

  document.getElementById('hp').textContent = player.hp;
  document.getElementById('ammo').textContent = player.reloadTimer > 0 ? '재장전' : player.ammo;
  document.getElementById('qStat').textContent = player.qCooldown <= 0 ? '준비' : player.qCooldown.toFixed(1) + 's';
  document.getElementById('eStat').textContent = player.eCooldown <= 0 ? '준비' : player.eCooldown.toFixed(1) + 's';
  document.getElementById('enemiesLeft').textContent = aliveEnemies;
  document.getElementById('timer').textContent = spike.planted
    ? `💣 ${{spike.detonateTimer.toFixed(1)}}s`
    : `00:${{String(Math.max(0, Math.ceil(roundTime))).padStart(2, '0')}}`;
}}

function draw() {{
  ctx.clearRect(0, 0, W, H);

  if (bgLoaded) {{
    ctx.drawImage(bgImg, 0, 0, W, H);
  }} else {{
    ctx.strokeStyle = 'rgba(255,255,255,0.04)';
    for (let x = 0; x < W; x += 45) {{ ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }}
    for (let y = 0; y < H; y += 45) {{ ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }}
  }}

  for (let s of sites) {{
    ctx.beginPath(); ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(255, 70, 85, 0.16)'; ctx.fill();
    ctx.strokeStyle = '#ff4655'; ctx.lineWidth = 2; ctx.setLineDash([6, 4]); ctx.stroke(); ctx.setLineDash([]);
    ctx.fillStyle = '#ff4655'; ctx.font = 'bold 28px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(s.name, s.x, s.y);
  }}

  for (let w of walls) {{
    ctx.fillStyle = w.color; ctx.fillRect(w.x, w.y, w.w, w.h);
    ctx.strokeStyle = 'rgba(255,255,255,0.28)'; ctx.lineWidth = 2; ctx.strokeRect(w.x, w.y, w.w, w.h);
  }}

  for (let item of items) {{
    if (!item.active) continue;
    ctx.beginPath(); ctx.arc(item.x, item.y, 12, 0, Math.PI * 2);
    ctx.fillStyle = item.type === 'heal' ? '#10b981' : '#f59e0b'; ctx.fill();
    ctx.fillStyle = '#fff'; ctx.font = 'bold 14px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(item.type === 'heal' ? '+' : 'A', item.x, item.y + 1);
  }}

  if (cove.active) {{
    ctx.beginPath(); ctx.arc(cove.x, cove.y, cove.r, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(6, 182, 212, 0.25)'; ctx.fill();
    ctx.strokeStyle = '#22d3ee'; ctx.lineWidth = 3; ctx.stroke();
  }}
  if (waterWall.active) {{
    ctx.beginPath(); ctx.moveTo(waterWall.x1, waterWall.y1); ctx.lineTo(waterWall.x2, waterWall.y2);
    ctx.strokeStyle = 'rgba(6, 182, 212, 0.78)'; ctx.lineWidth = 14; ctx.lineCap = 'round'; ctx.stroke();
    ctx.strokeStyle = '#a5f3fc'; ctx.lineWidth = 4; ctx.stroke();
  }}

  if (spike.planted) {{
    let pulse = (Math.sin(performance.now() / 120) + 1) * 10;
    ctx.beginPath(); ctx.arc(spike.x, spike.y, 10 + pulse, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(255, 70, 85, 0.35)'; ctx.fill();
    ctx.fillStyle = '#ff4655'; ctx.fillRect(spike.x - 6, spike.y - 6, 12, 12);
  }}

  for (let e of enemies) {{
    if (!e.alive) continue;
    ctx.beginPath(); ctx.arc(e.x, e.y, e.r, 0, Math.PI * 2);
    ctx.fillStyle = '#ff4655'; ctx.fill();
    ctx.strokeStyle = '#fff'; ctx.lineWidth = 2; ctx.stroke();
  }}

  ctx.save();
  ctx.translate(player.x, player.y);
  ctx.rotate(player.angle);
  if (harborLoaded) {{
    ctx.drawImage(harborImg, -22, -22, 44, 44);
  }} else {{
    ctx.beginPath(); ctx.arc(0, 0, player.r, 0, Math.PI * 2);
    ctx.fillStyle = '#06b6d4'; ctx.fill();
    ctx.strokeStyle = '#fff'; ctx.lineWidth = 2; ctx.stroke();
    ctx.fillStyle = '#e2e8f0'; ctx.fillRect(8, -3, 14, 6);
  }}
  ctx.restore();

  for (let b of bullets) {{
    ctx.beginPath(); ctx.arc(b.x, b.y, 4, 0, Math.PI * 2);
    ctx.fillStyle = b.owner === 'player' ? '#facc15' : '#fb7185'; ctx.fill();
  }}

  if (gameState !== 'playing') {{
    ctx.fillStyle = 'rgba(0,0,0,0.55)'; ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = gameState === 'win' ? '#22d3ee' : '#ff4655';
    ctx.font = 'bold 48px sans-serif'; ctx.textAlign = 'center';
    ctx.fillText(gameState === 'win' ? 'VICTORY!' : 'DEFEAT', W / 2, H / 2);
  }}
}}

function loop(now) {{
  let dt = Math.min((now - lastTime) / 1000, 0.05);
  lastTime = now;
  update(dt); draw();
  requestAnimationFrame(loop);
}}

initGame();
requestAnimationFrame(loop);
</script>
</body>
</html>
"""

components.html(game_html, height=640)
