import socket

from flask import Flask, jsonify, request

app = Flask(__name__)
votes = {"cats": 0, "dogs": 0}

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cats vs Dogs - The Ultimate Showdown</title>
<style>
  :root { --cat:#ff4fa3; --cat2:#ffb347; --dog:#2de2e6; --dog2:#3a7bff; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    min-height: 100vh; overflow-x: hidden; color: #fff;
    font-family: "Trebuchet MS", "Segoe UI", system-ui, sans-serif;
    background: linear-gradient(120deg, #1a0033, #2b0a5c, #04345c, #1a0033);
    background-size: 400% 400%; animation: bg 14s ease infinite;
    display: flex; flex-direction: column; align-items: center; padding: 24px 14px 40px;
  }
  @keyframes bg { 0%{background-position:0% 50%} 50%{background-position:100% 50%} 100%{background-position:0% 50%} }
  h1 {
    font-size: clamp(2.2rem, 7vw, 4.6rem); font-weight: 900; letter-spacing: 2px; text-align: center;
    text-shadow: 0 0 18px rgba(255,255,255,.35), 4px 4px 0 rgba(0,0,0,.35);
  }
  h1 .c { color: var(--cat); } h1 .d { color: var(--dog); }
  h1 .vs { display:inline-block; font-size:.55em; padding:0 .4em; animation: wob 1.6s ease-in-out infinite; }
  @keyframes wob { 0%,100%{transform:rotate(-10deg) scale(1)} 50%{transform:rotate(10deg) scale(1.25)} }
  .sub { margin: 6px 0 22px; opacity: .85; font-size: 1.1rem; text-align:center; }
  .arena { display: flex; gap: 26px; flex-wrap: wrap; justify-content: center; width: 100%; max-width: 980px; }
  .card {
    flex: 1 1 360px; border-radius: 28px; padding: 26px 18px 22px; text-align: center; cursor: pointer;
    border: 4px solid rgba(255,255,255,.55); position: relative; overflow: hidden;
    box-shadow: 0 12px 40px rgba(0,0,0,.45); transition: transform .15s, box-shadow .15s;
    user-select: none; -webkit-tap-highlight-color: transparent;
  }
  .card:hover { transform: translateY(-8px) rotate(-1.5deg) scale(1.03); box-shadow: 0 22px 55px rgba(0,0,0,.55); }
  .card:active { transform: scale(.94); }
  .card.cats { background: linear-gradient(145deg, var(--cat), var(--cat2)); }
  .card.dogs { background: linear-gradient(145deg, var(--dog2), var(--dog)); }
  .pet { font-size: clamp(5rem, 16vw, 8rem); display: inline-block; animation: bounce 1.4s ease-in-out infinite; filter: drop-shadow(0 8px 6px rgba(0,0,0,.35)); }
  .dogs .pet { animation-delay: .35s; }
  @keyframes bounce { 0%,100%{transform:translateY(0) rotate(-4deg)} 50%{transform:translateY(-18px) rotate(4deg)} }
  .name { font-size: 2rem; font-weight: 900; letter-spacing: 3px; text-shadow: 2px 2px 0 rgba(0,0,0,.3); }
  .count { font-size: 4rem; font-weight: 900; line-height: 1.1; text-shadow: 3px 3px 0 rgba(0,0,0,.3); }
  .btn { margin-top: 8px; display:inline-block; padding: 10px 26px; border-radius: 40px; font-weight: 900; font-size: 1.1rem;
         background: #fff; color: #222; box-shadow: 0 5px 0 rgba(0,0,0,.3); }
  .card.pop .count { animation: pop .35s; } @keyframes pop { 50%{transform:scale(1.5)} }
  .tug { width: 100%; max-width: 980px; margin: 30px 0 8px; height: 46px; border-radius: 30px; overflow: hidden; display: flex;
         border: 4px solid rgba(255,255,255,.6); box-shadow: 0 8px 28px rgba(0,0,0,.45); position: relative; }
  .tug .a { background: linear-gradient(90deg, var(--cat), var(--cat2)); width: 50%; transition: width .6s cubic-bezier(.2,1.4,.4,1); }
  .tug .b { background: linear-gradient(90deg, var(--dog), var(--dog2)); flex: 1; }
  .tug .knot { position:absolute; top:50%; left:50%; transform:translate(-50%,-50%); font-size:2rem; transition:left .6s cubic-bezier(.2,1.4,.4,1); }
  .pct { display:flex; justify-content:space-between; width:100%; max-width:980px; font-weight:900; font-size:1.2rem; padding:0 10px; }
  #banner { margin: 22px 0 6px; font-size: clamp(1.4rem, 4vw, 2.2rem); font-weight: 900; text-align: center;
            padding: 12px 28px; border-radius: 40px; background: rgba(255,255,255,.14); backdrop-filter: blur(6px);
            animation: glow 2s ease-in-out infinite; }
  @keyframes glow { 50% { box-shadow: 0 0 34px rgba(255,255,255,.45); } }
  .foot { margin-top: 26px; font-size: .95rem; opacity: .8; text-align:center; }
  .foot code { background: rgba(0,0,0,.35); padding: 3px 10px; border-radius: 12px; }
  .reset { margin-top: 12px; background: transparent; color: #fff; border: 2px dashed rgba(255,255,255,.5); border-radius: 30px; padding: 6px 18px; cursor: pointer; font-weight:700; }
  .float { position: fixed; bottom: -60px; font-size: 2rem; pointer-events: none; opacity: .75; animation: rise linear forwards; z-index: 0; }
  @keyframes rise { to { transform: translateY(-115vh) rotate(360deg); opacity: 0; } }
  canvas#fx { position: fixed; inset: 0; pointer-events: none; z-index: 10; }
  .arena, h1, .sub, .tug, .pct, #banner, .foot { position: relative; z-index: 2; }
</style>
</head>
<body>
<canvas id="fx"></canvas>
<h1><span class="c">CATS</span><span class="vs">&#9889;VS&#9889;</span><span class="d">DOGS</span></h1>
<p class="sub">Tap your champion! Every vote counts. &#127881;</p>

<div class="arena">
  <div class="card cats" id="cats" onclick="vote('cats', event)">
    <div class="pet">&#128049;</div>
    <div class="name">TEAM CATS</div>
    <div class="count" id="cCats">0</div>
    <span class="btn">&#128062; MEOW-TE FOR ME</span>
  </div>
  <div class="card dogs" id="dogs" onclick="vote('dogs', event)">
    <div class="pet">&#128054;</div>
    <div class="name">TEAM DOGS</div>
    <div class="count" id="cDogs">0</div>
    <span class="btn">&#128054; WOOF FOR THE WIN</span>
  </div>
</div>

<div class="tug"><div class="a" id="barA"></div><div class="b"></div><div class="knot" id="knot">&#129698;</div></div>
<div class="pct"><span id="pCats" style="color:var(--cat)">50%</span><span id="pDogs" style="color:var(--dog)">50%</span></div>
<div id="banner">&#129309; It's a tie! Cast the deciding vote!</div>
<div class="foot">Served by pod <code>__HOST__</code> &middot; version v3 &#127752;</div>
<button class="reset" onclick="reset()">&#128260; New round</button>

<script>
const fx = document.getElementById('fx'), ctx = fx.getContext('2d');
function size(){ fx.width = innerWidth; fx.height = innerHeight; } size(); onresize = size;
let parts = [];
const EMO = {cats: ['\\u{1F63B}','\\u{1F431}','\\u{1F43E}','\\u{1F4A5}','\\u{2B50}'], dogs: ['\\u{1F436}','\\u{1F9B4}','\\u{1F43E}','\\u{1F3BE}','\\u{2B50}']};
function burst(x, y, side){
  for (let i = 0; i < 38; i++) {
    const a = Math.random() * Math.PI * 2, s = 4 + Math.random() * 9;
    parts.push({x, y, vx: Math.cos(a)*s, vy: Math.sin(a)*s - 5, life: 70 + Math.random()*30,
      e: EMO[side][i % 5], r: 14 + Math.random()*16, rot: Math.random()*6});
  }
  if (!raf) loop();
}
let raf = 0;
function loop(){
  ctx.clearRect(0,0,fx.width,fx.height);
  parts = parts.filter(p => p.life > 0);
  for (const p of parts){
    p.x += p.vx; p.y += p.vy; p.vy += .35; p.life--; p.rot += .1;
    ctx.save(); ctx.globalAlpha = Math.min(1, p.life/30); ctx.translate(p.x,p.y); ctx.rotate(p.rot);
    ctx.font = p.r + 'px serif'; ctx.fillText(p.e, 0, 0); ctx.restore();
  }
  raf = parts.length ? requestAnimationFrame(loop) : 0;
}
function render(v){
  const total = v.cats + v.dogs, pc = total ? Math.round(v.cats*100/total) : 50;
  cCats.textContent = v.cats; cDogs.textContent = v.dogs;
  barA.style.width = pc + '%'; knot.style.left = pc + '%';
  pCats.textContent = pc + '%'; pDogs.textContent = (100-pc) + '%';
  banner.innerHTML = v.cats === v.dogs ? '&#129309; It\\'s a tie! Cast the deciding vote!'
    : v.cats > v.dogs ? '&#128572; Cats are winning by ' + (v.cats-v.dogs) + '! Dogs, wake up!'
    : '&#128021; Dogs are winning by ' + (v.dogs-v.cats) + '! Cats, fight back!';
}
async function vote(side, ev){
  burst(ev.clientX, ev.clientY, side);
  const card = document.getElementById(side); card.classList.remove('pop'); void card.offsetWidth; card.classList.add('pop');
  const r = await fetch('/vote', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({choice: side})});
  render(await r.json());
}
async function reset(){ render(await (await fetch('/reset', {method:'POST'})).json()); }
async function poll(){ try { render(await (await fetch('/api/votes')).json()); } catch(e){} }
poll(); setInterval(poll, 3000);
setInterval(() => {
  const f = document.createElement('div'); f.className = 'float';
  f.textContent = ['\\u{1F431}','\\u{1F436}','\\u{1F43E}','\\u{1F408}','\\u{1F415}'][Math.floor(Math.random()*5)];
  f.style.left = Math.random()*100 + 'vw'; f.style.animationDuration = (6 + Math.random()*6) + 's';
  document.body.appendChild(f); setTimeout(() => f.remove(), 12000);
}, 700);
</script>
</body>
</html>"""


@app.route("/")
def index():
    return PAGE.replace("__HOST__", socket.gethostname())


@app.route("/vote", methods=["POST"])
def vote():
    choice = request.form.get("choice") or (request.get_json(silent=True) or {}).get("choice")
    if choice not in votes:
        return jsonify(error="choice must be cats or dogs"), 400
    votes[choice] += 1
    return jsonify(votes)


@app.route("/api/votes")
def get_votes():
    return jsonify(votes)


@app.route("/reset", methods=["POST"])
def reset():
    votes["cats"] = votes["dogs"] = 0
    return jsonify(votes)


@app.route("/healthz")
def healthz():
    return jsonify(status="ok")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=80)
