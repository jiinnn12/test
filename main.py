```python
import streamlit as st
import streamlit.components.v1 as components
from pathlib import Path
import base64
import json

st.set_page_config(
    page_title="VALORANT : BUSAN 2D",
    layout="wide"
)

# -----------------------------
# 캐릭터 설정
# -----------------------------

CHARACTERS = {
    "소바": {"file": "sova"},
    "제트": {"file": "jett"},
    "하버": {"file": "harbor"},
    "네온": {"file": "neon"},
    "세이지": {"file": "sage"}
}

def load_image(filename):
    folders = ["image", "images"]

    extensions = [".png", ".jpg", ".jpeg", ".webp"]

    for folder in folders:
        for ext in extensions:
            path = Path(folder) / (filename + ext)

            if path.exists():
                with open(path, "rb") as f:
                    data = base64.b64encode(f.read()).decode()

                if ext == ".png":
                    mime = "image/png"
                elif ext in [".jpg", ".jpeg"]:
                    mime = "image/jpeg"
                else:
                    mime = "image/webp"

                return f"data:{mime};base64,{data}"

    return ""


# -----------------------------
# 부산 배경 설정
# -----------------------------

background = load_image("busan_bg")

if background:
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image:
                linear-gradient(
                    rgba(5, 15, 30, 0.65),
                    rgba(5, 15, 30, 0.65)
                ),
                url("{background}");
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }}

        h1, h2, h3, p, label {{
            color: white;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

# -----------------------------
# 게임 화면
# -----------------------------

st.title("🎯 VALORANT : BUSAN 2D")
st.write("마우스로 에너지 탄환을 발사해 목표물을 맞혀 보세요!")

selected = st.selectbox(
    "캐릭터 선택",
    list(CHARACTERS.keys())
)

player_image = load_image(CHARACTERS[selected]["file"])

if not player_image:
    st.warning(
        f"{selected} 이미지가 없어요. "
        "image 폴더에 캐릭터 사진을 넣어 주세요."
    )

player_json = json.dumps(player_image)

game_html = """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">

<style>
body {
    margin: 0;
    background: #081525;
    font-family: Arial, sans-serif;
    overflow: hidden;
}

canvas {
    display: block;
    margin: auto;
    background: linear-gradient(
        #123b55,
        #071a2d
    );
    border: 3px solid #00d9ff;
    border-radius: 10px;
    cursor: crosshair;
}

#info {
    color: white;
    text-align: center;
    font-size: 18px;
    padding: 8px;
}
</style>
</head>

<body>

<div id="info">
    WASD : 이동 |
    마우스 클릭 : 에너지 탄환 발사
</div>

<canvas id="game" width="900" height="540"></canvas>

<script>
const canvas = document.getElementById("game");
const ctx = canvas.getContext("2d");

const playerImageData = PLAYER_IMAGE;
const playerImage = new Image();

let imageReady = false;

if (playerImageData) {
    playerImage.onload = () => imageReady = true;
    playerImage.src = playerImageData;
}

let player = {
    x: 450,
    y: 450,
    size: 42,
    speed: 5
};

let keys = {};
let bullets = [];
let enemies = [];

let score = 0;
let gameOver = false;
let spawnTimer = 0;

let mouse = {
    x: 450,
    y: 200
};

document.addEventListener("keydown", (e) => {
    keys[e.key.toLowerCase()] = true;
});

document.addEventListener("keyup", (e) => {
    keys[e.key.toLowerCase()] = false;
});

function getMousePosition(e) {
    const rect = canvas.getBoundingClientRect();

    mouse.x = (e.clientX - rect.left) * canvas.width / rect.width;
    mouse.y = (e.clientY - rect.top) * canvas.height / rect.height;
}

canvas.addEventListener("mousemove", getMousePosition);

// 마우스를 클릭하면 에너지 탄환 발사
canvas.addEventListener("mousedown", (e) => {
    if (gameOver) return;

    getMousePosition(e);

    const dx = mouse.x - player.x;
    const dy = mouse.y - player.y;
    const distance = Math.sqrt(dx * dx + dy * dy);

    if (distance === 0) return;

    bullets.push({
        x: player.x,
        y: player.y,
        vx: dx / distance * 10,
        vy: dy / distance * 10
    });
});

function drawBackground() {
    // 부산 바다 느낌의 배경
    let gradient = ctx.createLinearGradient(
        0, 0, 0, 540
    );

    gradient.addColorStop(0, "#174e70");
    gradient.addColorStop(1, "#071b32");

    ctx.fillStyle = gradient;
    ctx.fillRect(0, 0, 900, 540);

    // 바다 물결
    ctx.strokeStyle = "rgba(100,220,255,0.25)";
    ctx.lineWidth = 2;

    for (let i = 0; i < 5; i++) {
        ctx.beginPath();
        ctx.moveTo(0, 300 + i * 45);
        ctx.lineTo(900, 300 + i * 45);
        ctx.stroke();
    }

    // 건물
    ctx.fillStyle = "#102d43";

    for (let i = 0; i < 12; i++) {
        let x = i * 85;

        ctx.fillRect(
            x,
            170 + (i % 3) * 25,
            65,
            230
        );
    }

    // 건물 창문
    ctx.fillStyle = "#53dfff";

    for (let x = 0; x < 900; x += 85) {
        for (let y = 200; y < 350; y += 35) {
            ctx.fillRect(x + 12, y, 8, 12);
            ctx.fillRect(x + 35, y, 8, 12);
        }
    }
}

function drawPlayer() {
    if (imageReady) {
        ctx.drawImage(
            playerImage,
            player.x - 25,
            player.y - 25,
            50,
            50
        );
    } else {
        ctx.fillStyle = "#00d9ff";
        ctx.beginPath();
        ctx.arc(
            player.x,
            player.y,
            22,
            0,
            Math.PI * 2
        );
        ctx.fill();
    }
}

function drawBullets() {
    ctx.fillStyle = "#00f0ff";

    bullets.forEach(b => {
        ctx.beginPath();
        ctx.arc(b.x, b.y, 6, 0, Math.PI * 2);
        ctx.fill();

        ctx.shadowBlur = 15;
        ctx.shadowColor = "#00eaff";
        ctx.fill();
        ctx.shadowBlur = 0;
    });
}

function drawEnemies() {
    enemies.forEach(enemy => {
        ctx.fillStyle = "#ff5268";

        ctx.beginPath();
        ctx.arc(
            enemy.x,
            enemy.y,
            enemy.size,
            0,
            Math.PI * 2
        );
        ctx.fill();

        ctx.fillStyle = "white";
        ctx.beginPath();
        ctx.arc(
            enemy.x,
            enemy.y,
            8,
            0,
            Math.PI * 2
        );
        ctx.fill();
    });
}

function spawnEnemy() {
    enemies.push({
        x: 40 + Math.random() * 820,
        y: -20,
        size: 20,
        speed: 1.5 + Math.random() * 1.5
    });
}

function update() {
    if (gameOver) return;

    // 캐릭터 이동
    if (keys["w"] || keys["arrowup"]) {
        player.y -= player.speed;
    }

    if (keys["s"] || keys["arrowdown"]) {
        player.y += player.speed;
    }

    if (keys["a"] || keys["arrowleft"]) {
        player.x -= player.speed;
    }

    if (keys["d"] || keys["arrowright"]) {
        player.x += player.speed;
    }

    player.x = Math.max(25, Math.min(875, player.x));
    player.y = Math.max(25, Math.min(515, player.y));

    // 탄환 이동
    bullets.forEach(b => {
        b.x += b.vx;
        b.y += b.vy;
    });

    bullets = bullets.filter(
        b =>
            b.x > 0 &&
            b.x < 900 &&
            b.y > 0 &&
            b.y < 540
    );

    // 적 생성
    spawnTimer++;

    if (spawnTimer > 65) {
        spawnEnemy();
        spawnTimer = 0;
    }

    // 적 이동
    enemies.forEach(enemy => {
        enemy.y += enemy.speed;
    });

    // 탄환과 적 충돌 확인
    for (let i = enemies.length - 1; i >= 0; i--) {
        let enemy = enemies[i];
        let hit = false;

        for (let j = bullets.length - 1; j >= 0; j--) {
            let bullet = bullets[j];

            let dx = enemy.x - bullet.x;
            let dy = enemy.y - bullet.y;
            let distance = Math.sqrt(dx * dx + dy * dy);

            if (distance < enemy.size + 6) {
                enemies.splice(i, 1);
                bullets.splice(j, 1);
                score += 10;
                hit = true;
                break;
            }
        }

        if (hit) continue;

        if (enemy.y > 540) {
            enemies.splice(i, 1);
        }
    }
}

function drawUI() {
    ctx.fillStyle = "white";
    ctx.font = "bold 24px Arial";

    ctx.fillText("SCORE : " + score, 20, 35);
}

function loop() {
    update();

    drawBackground();
    drawEnemies();
    drawBullets();
    drawPlayer();
    drawUI();

    requestAnimationFrame(loop);
}

loop();
</script>

</body>
</html>
"""

game_html = game_html.replace(
    "PLAYER_IMAGE",
    player_json
)

components.html(
    game_html,
    height=600,
    scrolling=False
)
```
