import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="VALORANT: BUSAN 2D", layout="wide")

st.markdown("""
    <style>
        .block-container { padding-top: 1.5rem; padding-bottom: 1rem; }
        header { visibility: hidden; }
    </style>
""", unsafe_allow_html=True)

st.title("🎯 VALORANT : BUSAN (2D Spike Rush)")
st.caption("이동: WASD | 조준·사격: 마우스 좌클릭 | 스파이크 설치: A/B 구역에서 F 꾹 | 재장전: R | 대시(제트 E): Shift/E")

game_html = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * { box-sizing: border-box; user-select: none; }
  body {
    margin: 0;
    background: #0f1923;
    display: flex;
    flex-direction: column;
    align-items: center;
    font-family: 'Segoe UI', sans-serif;
    color: #ece8e1;
  }
  #hud {
    width: 900px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 16px;
    background: #1b2733;
    border-bottom: 2px solid #ff4655;
    font-weight: bold;
    font-size: 14px;
  }
  .badge {
    background: #ff4655;
    color: white;
    padding: 2px 8px;
    border-radius: 3px;
    margin-right: 6px;
  }
  #timer {
    font-size: 20px;
    color: #ff4655;
    letter-spacing: 1px;
  }
  canvas {
    background: #12212e;
    border: 2px solid #2b3e50;
    cursor: crosshair;
    display: block;
  }
  #controls {
    width: 900px;
    display: flex;
    justify-content: space-between;
    padding: 8px 4px;
    font-size: 13px;
    color: #9bb1c9;
  }
  button {
    background: #ff4655;
    color: white;
    border: none;
    padding: 6px 14px;
    border-radius: 4px;
    font-weight: bold;
    cursor: pointer;
  }
  button:hover { background: #e03e4b; }
</style>
</head>
<body>

<div id="hud">
  <div><span class="badge">BUSAN</span> HP: <span id="hp">100</span> | 탄약: <span id="ammo">25</span>/25 | 대시: <span id="dash">준비</span></div>
  <div id="timer">00:45</div>
  <div>남은 적: <span id="enemiesLeft">4</span> | 라운드: <span id="score">0 - 0</span></div>
</div>

<canvas id="game" width="900" height="540"></canvas>

<div id="controls">
  <span id="statusMsg">A 또는 B 사이트로 이동해 적을 처치하거나 F키를 눌러 스파이크를 설치하세요!</span>
  <button onclick="resetRound()">새 라운드 시작</button>
</div>

<script>
const canvas = document.getElementById('game');
const ctx = canvas.getContext('2d');

const W = canvas.width;
const H = canvas.height;

// 부산 감천문화마을/광안리 컬러의 엄폐물(건물) 배치
const walls = [
  {x: 180, y: 120, w: 90, h: 120, color: '#3b82f6'}, // 파랑 지붕
  {x: 180, y: 310, w: 90, h: 110, color: '#f59e0b'}, // 노랑 지붕
  {x: 390, y: 200, w: 120, h: 140, color: '#10b981'}, // 민트 지붕 (중앙 미드)
  {x: 610, y: 90, w: 80, h: 120, color: '#ec4899'},  // 핑크 지붕
  {x: 610, y: 330, w: 80, h: 120, color: '#6366f1'}, // 보라 지붕
  {x: 410, y: 40, w: 80, h: 60, color: '#0ea5e9'},   // 상단 박스
  {x: 410, y: 440, w: 80, h: 60, color: '#f97316'},  // 하단 박스
];

// 스파이크 설치 구역 (A, B 사이트)
const sites = [
  {name: 'A', x: 740, y: 110, r: 65},
  {name: 'B', x: 740, y: 420, r: 65}
];

let keys = {};
let mouse = {x: W/2, y: H/2, down: false};

let player, enemies, bullets, spike, gameState, winCount = 0, loseCount = 0;
let roundTime = 45;
let lastTime = performance.now();

function initGame() {
  player = {
    x: 80, y: H/2, r: 14, speed: 190, hp: 100,
    angle: 0, ammo: 25, maxAmmo: 25, reloadTimer: 0,
    dashCooldown: 0, dashTimer: 0, dashDx: 0, dashDy: 0
  };
  bullets = [];
  spike = {
    planted: false, x: 0, y: 0,
    plantProgress: 0, plantTime: 1.5,
    detonateTimer: 10.0, siteName: ''
  };
  // 적 봇 4명 스폰 (A/B/미드)
  enemies = [
    {x: 560, y: 160, r: 14, hp: 60, shootTimer: 1.2, alive: true},
    {x: 560, y: 390, r: 14, hp: 60, shootTimer: 1.5, alive: true},
    {x: 780, y: 120, r: 14, hp: 80, shootTimer: 1.0, alive: true},
    {x: 780, y: 420, r: 14, hp: 80, shootTimer: 1.8, alive: true}
  ];
  roundTime = 45;
  gameState = 'playing'; // playing, win, lose
  document.getElementById('statusMsg').textContent = 'A 또는 B 사이트로 이동해 적을 처치하거나 F키를 눌러 스파이크를 설치하세요!';
}

function resetRound() {
  initGame();
}

// 원-사각형 충돌 판정
function circleRectCollide(cx, cy, cr, rx, ry, rw, rh) {
  let testX = Math.max(rx, Math.min(cx, rx + rw));
  let testY = Math.max(ry, Math.min(cy, ry + rh));
  let dx = cx - testX;
  let dy = cy - testY;
  return (dx * dx + dy * dy) < (cr * cr);
}

function resolveWalls(ent) {
  if (ent.x - ent.r < 0) ent.x = ent.r;
  if (ent.x + ent.r > W) ent.x = W - ent.r;
  if (ent.y - ent.r < 0) ent.y = ent.r;
  if (ent.y + ent.r > H) ent.y = H - ent.r;

  for (let w of walls) {
    if (circleRectCollide(ent.x, ent.y, ent.r, w.x, w.y, w.w, w.h)) {
      let cx = w.x + w.w / 2;
      let cy = w.y + w.h / 2;
      let overlapX = (ent.r + w.w / 2) - Math.abs(ent.x - cx);
      let overlapY = (ent.r + w.h / 2) - Math.abs(ent.y - cy);
      if (overlapX < overlapY) {
        ent.x += ent.x < cx ? -overlapX : overlapX;
      } else {
        ent.y += ent.y < cy ? -overlapY : overlapY;
      }
    }
  }
}

window.addEventListener('keydown', e => {
  keys[e.code] = true;
  if (e.code === 'KeyR' && player.reloadTimer <= 0 && player.ammo < player.maxAmmo) {
    player.reloadTimer = 1.0;
  }
  if ((e.code === 'KeyE' || e.code === 'ShiftLeft') && player.dashCooldown <= 0 && gameState === 'playing') {
    let dx = 0, dy = 0;
    if (keys['KeyW']) dy -= 1;
    if (keys['KeyS']) dy += 1;
    if (keys['KeyA']) dx -= 1;
    if (keys['KeyD']) dx += 1;
    if (dx === 0 && dy === 0) {
      dx = Math.cos(player.angle);
      dy = Math.sin(player.angle);
    }
    let len = Math.hypot(dx, dy) || 1;
    player.dashDx = dx / len;
    player.dashDy = dy / len;
    player.dashTimer = 0.16;
    player.dashCooldown = 3.0;
  }
});
window.addEventListener('keyup', e => keys[e.code] = false);
canvas.addEventListener('mousemove', e => {
  const rect = canvas.getBoundingClientRect();
  mouse.x = e.clientX - rect.left;
  mouse.y = e.clientY - rect.top;
});
canvas.addEventListener('mousedown', () => {
  if (gameState !== 'playing') return;
  if (player.ammo > 0 && player.reloadTimer <= 0) {
    shoot(player.x, player.y, player.angle, 'player', 680, 30);
    player.ammo--;
  }
});

function shoot(x, y, angle, owner, speed, dmg) {
  bullets.push({
    x: x + Math.cos(angle) * 18,
    y: y + Math.sin(angle) * 18,
    vx: Math.cos(angle) * speed,
    vy: Math.sin(angle) * speed,
    owner, dmg
  });
}

function update(dt) {
  if (gameState !== 'playing') return;

  // 타이머
  if (!spike.planted) {
    roundTime -= dt;
    if (roundTime <= 0) {
      endRound(false, '시간 초과! 스파이크를 설치하지 못했습니다.');
    }
  } else {
    spike.detonateTimer -= dt;
    if (spike.detonateTimer <= 0) {
      endRound(true, '스파이크 폭발 성공! 공격팀 승리!');
    }
  }

  // 플레이어 재장전/대시 쿨타임
  if (player.reloadTimer > 0) {
    player.reloadTimer -= dt;
    if (player.reloadTimer <= 0) player.ammo = player.maxAmmo;
  }
  if (player.dashCooldown > 0) player.dashCooldown -= dt;

  // 이동
  if (player.dashTimer > 0) {
    player.dashTimer -= dt;
    player.x += player.dashDx * 620 * dt;
    player.y += player.dashDy * 620 * dt;
  } else {
    let dx = 0, dy = 0;
    if (keys['KeyW']) dy -= 1;
    if (keys['KeyS']) dy += 1;
    if (keys['KeyA']) dx -= 1;
    if (keys['KeyD']) dx += 1;
    if (dx !== 0 || dy !== 0) {
      let len = Math.hypot(dx, dy);
      player.x += (dx / len) * player.speed * dt;
      player.y += (dy / len) * player.speed * dt;
    }
  }
  resolveWalls(player);
  player.angle = Math.atan2(mouse.y - player.y, mouse.x - player.x);

  // 스파이크 설치 체크 (F 키)
  if (!spike.planted) {
    let inSite = sites.find(s => Math.hypot(player.x - s.x, player.y - s.y) < s.r);
    if (inSite && keys['KeyF']) {
      spike.plantProgress += dt;
      if (spike.plantProgress >= spike.plantTime) {
        spike.planted = true;
        spike.x = player.x;
        spike.y = player.y;
        spike.siteName = inSite.name;
        document.getElementById('statusMsg').textContent = `💣 ${inSite.name} 사이트에 스파이크 설치됨! 폭발까지 버티세요!`;
      }
    } else {
      spike.plantProgress = 0;
    }
  }

  // 적 AI 이동 & 사격
  let aliveEnemies = 0;
  for (let e of enemies) {
    if (!e.alive) continue;
    aliveEnemies++;
    let dist = Math.hypot(player.x - e.x, player.y - e.y);
    let ang = Math.atan2(player.y - e.y, player.x - e.x);

    // 플레이어가 가까우면 사격
    if (dist < 380) {
      e.shootTimer -= dt;
      if (e.shootTimer <= 0) {
        shoot(e.x, e.y, ang + (Math.random() - 0.5) * 0.14, 'enemy', 430, 12);
        e.shootTimer = 1.0 + Math.random() * 0.8;
      }
    }
  }

  if (aliveEnemies === 0) {
    endRound(true, '적 전원 처치! 공격팀 승리!');
  }

  // 총알 업데이트
  for (let i = bullets.length - 1; i >= 0; i--) {
    let b = bullets[i];
    b.x += b.vx * dt;
    b.y += b.vy * dt;

    // 화면 밖 또는 벽 충돌
    if (b.x < 0 || b.x > W || b.y < 0 || b.y > H ||
        walls.some(w => b.x > w.x && b.x < w.x + w.w && b.y > w.y && b.y < w.y + w.h)) {
      bullets.splice(i, 1);
      continue;
    }

    if (b.owner === 'player') {
      let hit = false;
      for (let e of enemies) {
        if (e.alive && Math.hypot(b.x - e.x, b.y - e.y) < e.r + 3) {
          e.hp -= b.dmg;
          if (e.hp <= 0) {
            e.alive = false;
            player.dashCooldown = 0; // 제트 스타일: 킬 내면 대시 초기화!
          }
          hit = true;
          break;
        }
      }
      if (hit) bullets.splice(i, 1);
    } else {
      if (Math.hypot(b.x - player.x, b.y - player.y) < player.r + 2) {
        player.hp -= b.dmg;
        bullets.splice(i, 1);
        if (player.hp <= 0) {
          player.hp = 0;
          endRound(false, '적의 사격에 쓰러졌습니다! 패배!');
        }
      }
    }
  }

  // HUD 업데이트
  document.getElementById('hp').textContent = player.hp;
  document.getElementById('ammo').textContent = player.reloadTimer > 0 ? '재장전' : player.ammo;
  document.getElementById('dash').textContent = player.dashCooldown <= 0 ? '준비' : player.dashCooldown.toFixed(1) + 's';
  document.getElementById('enemiesLeft').textContent = aliveEnemies;
  document.getElementById('timer').textContent = spike.planted
    ? `💣 ${spike.detonateTimer.toFixed(1)}s`
    : `00:${String(Math.max(0, Math.ceil(roundTime))).padStart(2, '0')}`;
  document.getElementById('score').textContent = `${winCount} - ${loseCount}`;
}

function endRound(win, msg) {
  gameState = win ? 'win' : 'lose';
  if (win) winCount++; else loseCount++;
  document.getElementById('score').textContent = `${winCount} - ${loseCount}`;
  document.getElementById('statusMsg').textContent = msg + ' (새 라운드 시작 버튼 클릭)';
}

function draw() {
  ctx.clearRect(0, 0, W, H);

  // 배경 그리드 (부산 야경 느낌)
  ctx.strokeStyle = 'rgba(255,255,255,0.04)';
  ctx.lineWidth = 1;
  for (let x = 0; x < W; x += 45) {
    ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
  }
  for (let y = 0; y < H; y += 45) {
    ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
  }

  // A, B 사이트 표시
  for (let s of sites) {
    ctx.beginPath();
    ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(255, 70, 85, 0.14)';
    ctx.fill();
    ctx.strokeStyle = '#ff4655';
    ctx.lineWidth = 2;
    ctx.setLineDash([6, 4]);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = '#ff4655';
    ctx.font = 'bold 28px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(s.name, s.x, s.y);
  }

  // 엄폐물(부산 감천문화마을 지붕)
  for (let w of walls) {
    ctx.fillStyle = w.color;
    ctx.fillRect(w.x, w.y, w.w, w.h);
    ctx.strokeStyle = 'rgba(255,255,255,0.25)';
    ctx.lineWidth = 2;
    ctx.strokeRect(w.x, w.y, w.w, w.h);
  }

  // 스파이크
  if (spike.planted) {
    let pulse = (Math.sin(performance.now() / 120) + 1) * 10;
    ctx.beginPath();
    ctx.arc(spike.x, spike.y, 10 + pulse, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(255, 70, 85, 0.35)';
    ctx.fill();
    ctx.fillStyle = '#ff4655';
    ctx.fillRect(spike.x - 6, spike.y - 6, 12, 12);
  }

  // 설치 진행 바
  if (!spike.planted && spike.plantProgress > 0) {
    let pct = spike.plantProgress / spike.plantTime;
    ctx.fillStyle = '#000';
    ctx.fillRect(player.x - 25, player.y - 32, 50, 8);
    ctx.fillStyle = '#facc15';
    ctx.fillRect(player.x - 24, player.y - 31, 48 * pct, 6);
  }

  // 적 봇
  for (let e of enemies) {
    if (!e.alive) continue;
    ctx.beginPath();
    ctx.arc(e.x, e.y, e.r, 0, Math.PI * 2);
    ctx.fillStyle = '#ff4655';
    ctx.fill();
    ctx.strokeStyle = '#fff';
    ctx.lineWidth = 2;
    ctx.stroke();
  }

  // 플레이어 (제트 컬러)
  ctx.save();
  ctx.translate(player.x, player.y);
  ctx.rotate(player.angle);
  ctx.beginPath();
  ctx.arc(0, 0, player.r, 0, Math.PI * 2);
  ctx.fillStyle = '#38bdf8';
  ctx.fill();
  ctx.strokeStyle = '#fff';
  ctx.lineWidth = 2;
  ctx.stroke();
  // 총신
  ctx.fillStyle = '#e2e8f0';
  ctx.fillRect(8, -3, 14, 6);
  ctx.restore();

  // 총알
  for (let b of bullets) {
    ctx.beginPath();
    ctx.arc(b.x, b.y, 4, 0, Math.PI * 2);
    ctx.fillStyle = b.owner === 'player' ? '#facc15' : '#fb7185';
    ctx.fill();
  }

  // 승리/패배 오버레이
  if (gameState !== 'playing') {
    ctx.fillStyle = 'rgba(0,0,0,0.55)';
    ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = gameState === 'win' ? '#38bdf8' : '#ff4655';
    ctx.font = 'bold 48px sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText(gameState === 'win' ? 'VICTORY!' : 'DEFEAT', W / 2, H / 2);
  }
}

function loop(now) {
  let dt = Math.min((now - lastTime) / 1000, 0.05);
  lastTime = now;
  update(dt);
  draw();
  requestAnimationFrame(loop);
}

initGame();
requestAnimationFrame(loop);
</script>
</body>
</html>
"""

components.html(game_html, height=640)
