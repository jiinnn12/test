```python
import streamlit as st
import streamlit.components.v1 as components
import base64
import os

st.set_page_config(
    page_title="VALORANT: BUSAN 2D",
    layout="wide"
)

# 이미지 불러오기
def img_to_base64(path):
    if os.path.exists(path):
        with open(path, "rb") as f:
            encoded = base64.b64encode(f.read()).decode("utf-8")

        ext = path.split(".")[-1].lower()
        if ext == "jpg":
            ext = "jpeg"

        return f"data:image/{ext};base64,{encoded}"

    return ""

BG_IMG_DATA = img_to_base64("style/busan_bg.png")
HARBOR_IMG_DATA = img_to_base64("style/harbor.png")

st.markdown(f"""
<style>
.stApp {{
    background-image:
        linear-gradient(rgba(15,25,35,0.55),rgba(15,25,35,0.55)),
        url("{BG_IMG_DATA}");
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
}}
.block-container {{
    padding-top: 1.5rem;
    padding-bottom: 1rem;
}}
header {{
    visibility: hidden;
}}
</style>
""", unsafe_allow_html=True)

st.title("VALORANT : BUSAN")
st.caption(
    "WASD 이동 | 마우스 이동 조준 | 좌클릭 발사 | "
    "F 스파이크 설치 | R 재장전 | Q 물 방패 | E 물 장벽"
)

game_html = f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">

<style>
* {{
    box-sizing: border-box;
    user-select: none;
}}

body {{
    margin: 0;
    background: transparent;
    display: flex;
    flex-direction: column;
    align-items: center;
    font-family: Arial, sans-serif;
    color: white;
}}

#hud {{
    width: 900px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px;
    background: rgba(15,25,35,0.95);
    border-bottom: 2px solid #06b6d4;
    font-size: 13px;
    font-weight: bold;
}}

.badge {{
    background: #06b6d4;
    color: #0f1923;
    padding: 4px 8px;
    margin-right: 5px;
}}

#timer {{
    font-size: 20px;
    color: #ff4655;
}}

canvas {{
    display: block;
    width: 900px;
    height: 540px;
    background: #12212e;
    border: 2px solid #2b3e50;
    cursor: crosshair;
    touch-action: none;
}}

#controls {{
    width: 900px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px;
    background: rgba(15,25,35,0.9);
    font-size: 13px;
}}

button {{
    background: #06b6d4;
    color: #0f1923;
    border: none;
    padding: 8px 14px;
    border-radius: 4px;
    font-weight: bold;
    cursor: pointer;
}}

button:hover {{
    background: #22d3ee;
}}

#quizModal {{
    display: none;
    position: fixed;
    top: 50%;
    left: 50%;
    transform: translate(-50%,-50%);
    background: #1b2733;
    border: 2px solid #06b6d4;
    border-radius: 10px;
    padding: 20px;
    width: 420px;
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
        Q: <span id="qStat">준비</span> |
        E: <span id="eStat">준비</span>
    </div>

    <div id="timer">00:45</div>

    <div>
        남은 적: <span id="enemiesLeft">4</span> |
        점수: <span id="score">0 - 0</span>
    </div>
</div>

<canvas id="game" width="900" height="540"></canvas>

<div id="quizModal">
    <h3 style="color:#22d3ee">부산 퀴즈</h3>
    <p id="quizQuestion"></p>
    <div id="quizOptions"></div>
    <p id="quizHint" style="color:#facc15"></p>
</div>

<div id="controls">
    <span id="statusMsg">
        마우스로 조준하고 클릭해서 발사하세요!
    </span>
    <button onclick="resetRound()">새 라운드</button>
</div>

<script>
const BUSAN_QUIZZES = [
    {{
        q: "알록달록한 집들로 유명한 부산의 마을은?",
        options: ["감천문화마을", "전주한옥마을", "북촌한옥마을"],
        answer: 0,
        hint: "부산 사하구에 있는 마을이에요."
    }},
    {{
        q: "광안리 해수욕장 앞에 있는 유명한 다리는?",
        options: ["광안대교", "인천대교", "마포대교"],
        answer: 0,
        hint: "밤에 아름다운 조명이 켜져요."
    }},
    {{
        q: "부산의 대표적인 해수욕장 중 하나는?",
        options: ["해운대", "경포대", "을왕리"],
        answer: 0,
        hint: "부산에서 가장 유명한 해수욕장 중 하나예요."
    }}
];

const HARBOR_IMG_URL = "{HARBOR_IMG_DATA}";

const harborImg = new Image();
let harborLoaded = false;

if (HARBOR_IMG_URL) {{
    harborImg.onload = () => harborLoaded = true;
    harborImg.src = HARBOR_IMG_URL;
}}

const canvas = document.getElementById("game");
const ctx = canvas.getContext("2d");

const W = canvas.width;
const H = canvas.height;

const walls = [
    {{x:180,y:120,w:90,h:120,color:"#3b82f6"}},
    {{x:180,y:310,w:90,h:110,color:"#f59e0b"}},
    {{x:390,y:200,w:120,h:140,color:"#10b981"}},
    {{x:610,y:90,w:80,h:120,color:"#ec4899"}},
    {{x:610,y:330,w:80,h:120,color:"#6366f1"}},
    {{x:410,y:40,w:80,h:60,color:"#0ea5e9"}},
    {{x:410,y:440,w:80,h:60,color:"#f97316"}}
];

const sites = [
    {{name:"A",x:740,y:110,r:65}},
    {{name:"B",x:740,y:420,r:65}}
];

let keys = {{}};

let mouse = {{
    x: 450,
    y: 270
}};

let player;
let enemies;
let bullets;
let items;
let cove;
let waterWall;
let spike;

let gameState = "playing";
let winCount = 0;
let loseCount = 0;
let roundTime = 45;

let lastTime = performance.now();
let quizOpen = false;
let currentQuiz = null;
let targetSiteName = "";

function initGame() {{
    player = {{
        x:80,
        y:270,
        r:16,
        speed:195,
        hp:100,
        angle:0,
        ammo:25,
        maxAmmo:25,
        reloadTimer:0,
        qCooldown:0,
        eCooldown:0
    }};

    bullets = [];

    enemies = [
        {{x:560,y:160,r:14,hp:60,shootTimer:1.2,alive:true}},
        {{x:560,y:390,r:14,hp:60,shootTimer:1.5,alive:true}},
        {{x:780,y:120,r:14,hp:80,shootTimer:1,alive:true}},
        {{x:780,y:420,r:14,hp:80,shootTimer:1.8,alive:true}}
    ];

    items = [
        {{x:325,y:270,type:"heal",active:true}},
        {{x:545,y:65,type:"ammo",active:true}},
        {{x:545,y:475,type:"heal",active:true}}
    ];

    cove = {{
        active:false,x:0,y:0,r:52,timer:0
    }};

    waterWall = {{
        active:false,x1:0,y1:0,x2:0,y2:0,timer:0
    }};

    spike = {{
        planted:false,x:0,y:0,detonateTimer:10,siteName:""
    }};

    roundTime = 45;
    gameState = "playing";
    quizOpen = false;

    document.getElementById("quizModal").style.display = "none";
    document.getElementById("statusMsg").textContent =
        "마우스로 조준하고 클릭해서 발사하세요!";
}}

function resetRound() {{
    initGame();
}}

function openQuiz(siteName) {{
    quizOpen = true;
    targetSiteName = siteName;

    currentQuiz =
        BUSAN_QUIZZES[
            Math.floor(Math.random() * BUSAN_QUIZZES.length)
        ];

    document.getElementById("quizQuestion").textContent =
        currentQuiz.q;

    document.getElementById("quizHint").textContent = "";

    const optDiv = document.getElementById("quizOptions");
    optDiv.innerHTML = "";

    currentQuiz.options.forEach((opt, idx) => {{
        const btn = document.createElement("button");
        btn.textContent = opt;
        btn.style.width = "100%";
        btn.onclick = () => checkQuizAnswer(idx);
        optDiv.appendChild(btn);
    }});

    document.getElementById("quizModal").style.display = "block";
}}

function checkQuizAnswer(idx) {{
    if (idx === currentQuiz.answer) {{
        document.getElementById("quizModal").style.display = "none";
        quizOpen = false;

        spike.planted = true;
        spike.x = player.x;
        spike.y = player.y;
        spike.siteName = targetSiteName;

        document.getElementById("statusMsg").textContent =
            "정답! " + targetSiteName + " 사이트에 설치 완료!";
    }} else {{
        document.getElementById("quizHint").textContent =
            currentQuiz.hint;
    }}
}}

function circleRectCollide(cx,cy,cr,rx,ry,rw,rh) {{
    let tx = Math.max(rx,Math.min(cx,rx+rw));
    let ty = Math.max(ry,Math.min(cy,ry+rh));
    let dx = cx-tx;
    let dy = cy-ty;
    return dx*dx+dy*dy < cr*cr;
}}

function resolveWalls(ent) {{
    ent.x = Math.max(ent.r,Math.min(W-ent.r,ent.x));
    ent.y = Math.max(ent.r,Math.min(H-ent.r,ent.y));

    for (let w of walls) {{
        if (circleRectCollide(
            ent.x,ent.y,ent.r,w.x,w.y,w.w,w.h
        )) {{
            let cx = w.x+w.w/2;
            let cy = w.y+w.h/2;

            let ox = ent.r+w.w/2-Math.abs(ent.x-cx);
            let oy = ent.r+w.h/2-Math.abs(ent.y-cy);

            if (ox<oy) ent.x += ent.x<cx ? -ox : ox;
            else ent.y += ent.y<cy ? -oy : oy;
        }}
    }}
}}

// 마우스 위치를 게임 화면 좌표로 변환
function updateAim(e) {{
    const rect = canvas.getBoundingClientRect();

    mouse.x =
        (e.clientX-rect.left)*canvas.width/rect.width;

    mouse.y =
        (e.clientY-rect.top)*canvas.height/rect.height;

    player.angle = Math.atan2(
        mouse.y-player.y,
        mouse.x-player.x
    );
}}

// 키보드 조작
window.addEventListener("keydown",e => {{
    keys[e.code] = true;

    if (gameState!=="playing" || quizOpen) return;

    if (
        e.code==="KeyR" &&
        player.reloadTimer<=0 &&
        player.ammo<player.maxAmmo
    ) {{
        player.reloadTimer = 1;
    }}

    if (e.code==="KeyQ" && player.qCooldown<=0) {{
        cove = {{
            active:true,
            x:player.x,
            y:player.y,
            r:52,
            timer:4.5
        }};
        player.qCooldown = 8;
    }}

    if (e.code==="KeyE" && player.eCooldown<=0) {{
        waterWall = {{
            active:true,
            x1:player.x,
            y1:player.y,
            x2:player.x+Math.cos(player.angle)*230,
            y2:player.y+Math.sin(player.angle)*230,
            timer:6
        }};
        player.eCooldown = 10;
    }}
}});

window.addEventListener("keyup",e => {{
    keys[e.code] = false;
}});

// 마우스 움직임으로 조준
canvas.addEventListener("pointermove",e => {{
    updateAim(e);
}});

// 마우스 클릭으로 발사
canvas.addEventListener("pointerdown",e => {{
    if (e.button !== 0) return;
    if (gameState!=="playing" || quizOpen) return;

    updateAim(e);

    if (player.ammo<=0 || player.reloadTimer>0) {{
        document.getElementById("statusMsg").textContent =
            "탄약이 부족합니다! R키를 눌러 재장전하세요.";
        return;
    }}

    // 클릭한 방향을 향해 발사
    shoot(
        player.x,
        player.y,
        player.angle,
        "player",
        680,
        30
    );

    player.ammo--;
}});

canvas.addEventListener("contextmenu",e => e.preventDefault());

function shoot(x,y,angle,owner,speed,dmg) {{
    bullets.push({{
        x:x+Math.cos(angle)*20,
        y:y+Math.sin(angle)*20,
        vx:Math.cos(angle)*speed,
        vy:Math.sin(angle)*speed,
        owner:owner,
        dmg:dmg
    }});
}}

function endRound(win,msg) {{
    if (gameState!=="playing") return;

    gameState = win ? "win" : "lose";

    if (win) winCount++;
    else loseCount++;

    document.getElementById("score").textContent =
        winCount+" - "+loseCount;

    document.getElementById("statusMsg").textContent = msg;
}}

function update(dt) {{
    if (gameState!=="playing" || quizOpen) return;

    if (!spike.planted) {{
        roundTime -= dt;

        if (roundTime<=0) {{
            endRound(false,"시간 초과! 패배!");
        }}
    }} else {{
        spike.detonateTimer -= dt;

        if (spike.detonateTimer<=0) {{
            endRound(true,"스파이크 폭발 성공! 승리!");
        }}
    }}

    if (player.reloadTimer>0) {{
        player.reloadTimer -= dt;

        if (player.reloadTimer<=0) {{
            player.ammo = player.maxAmmo;
        }}
    }}

    if (player.qCooldown>0) player.qCooldown -= dt;
    if (player.eCooldown>0) player.eCooldown -= dt;

    if (cove.active && (cove.timer-=dt)<=0) {{
        cove.active = false;
    }}

    if (waterWall.active && (waterWall.timer-=dt)<=0) {{
        waterWall.active = false;
    }}

    // 이동
    let dx=0,dy=0;

    if (keys["KeyW"]) dy--;
    if (keys["KeyS"]) dy++;
    if (keys["KeyA"]) dx--;
    if (keys["KeyD"]) dx++;

    if (dx || dy) {{
        let len = Math.hypot(dx,dy);
        player.x += dx/len*player.speed*dt;
        player.y += dy/len*player.speed*dt;
    }}

    resolveWalls(player);

    // 이동 중에도 마우스 방향 계속 유지
    player.angle = Math.atan2(
        mouse.y-player.y,
        mouse.x-player.x
    );

    // 아이템
    for (let item of items) {{
        if (
            item.active &&
            Math.hypot(player.x-item.x,player.y-item.y)<player.r+14
        ) {{
            if (item.type==="heal") {{
                player.hp = Math.min(100,player.hp+40);
            }}

            if (item.type==="ammo") {{
                player.ammo = player.maxAmmo;
                player.reloadTimer = 0;
            }}

            item.active = false;
        }}
    }}

    // 스파이크 설치
    if (!spike.planted && keys["KeyF"]) {{
        let site = sites.find(s =>
            Math.hypot(player.x-s.x,player.y-s.y)<s.r
        );

        if (site) {{
            keys["KeyF"] = false;
            openQuiz(site.name);
        }}
    }}

    // 적 움직임과 발사
    let aliveEnemies = 0;

    for (let e of enemies) {{
        if (!e.alive) continue;

        aliveEnemies++;

        let dist = Math.hypot(player.x-e.x,player.y-e.y);
        let angle = Math.atan2(player.y-e.y,player.x-e.x);

        if (dist<390 && (e.shootTimer-=dt)<=0) {{
            shoot(
                e.x,e.y,
                angle+(Math.random()-0.5)*0.14,
                "enemy",430,12
            );

            e.shootTimer = 1+Math.random()*0.8;
        }}
    }}

    if (aliveEnemies===0) {{
        endRound(true,"적 전원 처치! 승리!");
    }}

    // 탄환 이동과 충돌
    for (let i=bullets.length-1;i>=0;i--) {{
        let b = bullets[i];

        b.x += b.vx*dt;
        b.y += b.vy*dt;

        let outside =
            b.x<0 || b.x>W || b.y<0 || b.y>H;

        let hitWall = walls.some(w =>
            b.x>w.x && b.x<w.x+w.w &&
            b.y>w.y && b.y<w.y+w.h
        );

        if (outside || hitWall) {{
            bullets.splice(i,1);
            continue;
        }}

        if (b.owner==="enemy") {{
            if (
                cove.active &&
                Math.hypot(b.x-cove.x,b.y-cove.y)<cove.r
            ) {{
                bullets.splice(i,1);
                continue;
            }}

            if (
                Math.hypot(b.x-player.x,b.y-player.y)<player.r+3
            ) {{
                player.hp -= b.dmg;
                bullets.splice(i,1);

                if (player.hp<=0) {{
                    player.hp=0;
                    endRound(false,"패배!");
                }}
            }}
        }} else {{
            let hit = false;

            for (let enemy of enemies) {{
                if (
                    enemy.alive &&
                    Math.hypot(b.x-enemy.x,b.y-enemy.y)<enemy.r+4
                ) {{
                    enemy.hp -= b.dmg;

                    if (enemy.hp<=0) {{
                        enemy.alive = false;
                    }}

                    hit = true;
                    break;
                }}
            }}

            if (hit) bullets.splice(i,1);
        }}
    }}

    // 화면 정보
    document.getElementById("hp").textContent = player.hp;

    document.getElementById("ammo").textContent =
        player.reloadTimer>0 ? "재장전" : player.ammo;

    document.getElementById("qStat").textContent =
        player.qCooldown<=0
        ? "준비"
        : player.qCooldown.toFixed(1)+"s";

    document.getElementById("eStat").textContent =
        player.eCooldown<=0
        ? "준비"
        : player.eCooldown.toFixed(1)+"s";

    document.getElementById("enemiesLeft").textContent =
        enemies.filter(e=>e.alive).length;

    document.getElementById("timer").textContent =
        spike.planted
        ? "💣 "+spike.detonateTimer.toFixed(1)+"s"
        : "00:"+String(Math.max(0,Math.ceil(roundTime))).padStart(2,"0");
}}

function draw() {{
    ctx.clearRect(0,0,W,H);

    // 배경
    ctx.fillStyle="#12212e";
    ctx.fillRect(0,0,W,H);

    ctx.strokeStyle="rgba(255,255,255,0.05)";

    for (let x=0;x<W;x+=45) {{
        ctx.beginPath();
        ctx.moveTo(x,0);
        ctx.lineTo(x,H);
        ctx.stroke();
    }}

    for (let y=0;y<H;y+=45) {{
        ctx.beginPath();
        ctx.moveTo(0,y);
        ctx.lineTo(W,y);
        ctx.stroke();
    }}

    // 사이트
    for (let s of sites) {{
        ctx.beginPath();
        ctx.arc(s.x,s.y,s.r,0,Math.PI*2);
        ctx.fillStyle="rgba(255,70,85,0.16)";
        ctx.fill();

        ctx.strokeStyle="#ff4655";
        ctx.lineWidth=2;
        ctx.setLineDash([6,4]);
        ctx.stroke();
        ctx.setLineDash([]);

        ctx.fillStyle="#ff4655";
        ctx.font="bold 28px Arial";
        ctx.textAlign="center";
        ctx.fillText(s.name,s.x,s.y);
    }}

    // 장애물
    for (let w of walls) {{
        ctx.fillStyle=w.color;
        ctx.fillRect(w.x,w.y,w.w,w.h);

        ctx.strokeStyle="rgba(255,255,255,0.3)";
        ctx.strokeRect(w.x,w.y,w.w,w.h);
    }}

    // 아이템
    for (let item of items) {{
        if (!item.active) continue;

        ctx.beginPath();
        ctx.arc(item.x,item.y,12,0,Math.PI*2);

        ctx.fillStyle =
            item.type==="heal" ? "#10b981" : "#f59e0b";

        ctx.fill();

        ctx.fillStyle="white";
        ctx.font="bold 14px Arial";
        ctx.textAlign="center";

        ctx.fillText(
            item.type==="heal" ? "+" : "A",
            item.x,item.y+5
        );
    }}

    // Q 방패
    if (cove.active) {{
        ctx.beginPath();
        ctx.arc(cove.x,cove.y,cove.r,0,Math.PI*2);
        ctx.fillStyle="rgba(6,182,212,0.25)";
        ctx.fill();

        ctx.strokeStyle="#22d3ee";
        ctx.lineWidth=3;
        ctx.stroke();
    }}

    // E 물 장벽
    if (waterWall.active) {{
        ctx.beginPath();
        ctx.moveTo(waterWall.x1,waterWall.y1);
        ctx.lineTo(waterWall.x2,waterWall.y2);

        ctx.strokeStyle="rgba(6,182,212,0.8)";
        ctx.lineWidth=14;
        ctx.lineCap="round";
        ctx.stroke();
    }}

    // 스파이크
    if (spike.planted) {{
        ctx.fillStyle="#ff4655";
        ctx.fillRect(spike.x-6,spike.y-6,12,12);
    }}

    // 적
    for (let e of enemies) {{
        if (!e.alive) continue;

        ctx.beginPath();
        ctx.arc(e.x,e.y,e.r,0,Math.PI*2);
        ctx.fillStyle="#ff4655";
        ctx.fill();

        ctx.strokeStyle="white";
        ctx.lineWidth=2;
        ctx.stroke();
    }}

    // 플레이어
    ctx.save();
    ctx.translate(player.x,player.y);
    ctx.rotate(player.angle);

    if (harborLoaded) {{
        ctx.drawImage(harborImg,-22,-22,44,44);
    }} else {{
        ctx.beginPath();
        ctx.arc(0,0,player.r,0,Math.PI*2);
        ctx.fillStyle="#06b6d4";
        ctx.fill();

        ctx.strokeStyle="white";
        ctx.stroke();
    }}

    // 캐릭터가 바라보는 방향 표시
    ctx.fillStyle="#facc15";
    ctx.fillRect(12,-3,22,6);

    ctx.restore();

    // 탄환
    for (let b of bullets) {{
        ctx.beginPath();
        ctx.arc(b.x,b.y,5,0,Math.PI*2);

        ctx.fillStyle =
            b.owner==="player" ? "#facc15" : "#fb7185";

        ctx.shadowBlur=12;
        ctx.shadowColor=ctx.fillStyle;
        ctx.fill();
        ctx.shadowBlur=0;
    }}

    // 조준점
    ctx.beginPath();
    ctx.arc(mouse.x,mouse.y,8,0,Math.PI*2);
    ctx.strokeStyle="#ffffff";
    ctx.lineWidth=1.5;
    ctx.stroke();

    ctx.beginPath();
    ctx.moveTo(mouse.x-13,mouse.y);
    ctx.lineTo(mouse.x+13,mouse.y);
    ctx.moveTo(mouse.x,mouse.y-13);
    ctx.lineTo(mouse.x,mouse.y+13);
    ctx.stroke();

    // 승리 / 패배
    if (gameState!=="playing") {{
        ctx.fillStyle="rgba(0,0,0,0.6)";
        ctx.fillRect(0,0,W,H);

        ctx.fillStyle =
            gameState==="win" ? "#22d3ee" : "#ff4655";

        ctx.font="bold 48px Arial";
        ctx.textAlign="center";

        ctx.fillText(
            gameState==="win" ? "VICTORY!" : "DEFEAT",
            W/2,H/2
        );
    }}
}}

function loop(now) {{
    let dt=Math.min((now-lastTime)/1000,0.05);
    lastTime=now;

    update(dt);
    draw();

    requestAnimationFrame(loop);
}}

initGame();
requestAnimationFrame(loop);
</script>

</body>
</html>
"""

components.html(game_html, height=640, scrolling=False)
```
