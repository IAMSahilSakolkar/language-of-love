import http.server
import socketserver
import threading
import webbrowser

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>The Language of Love — 3D Typographic Peony-Rose</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { background: #030306; overflow: hidden; font-family: system-ui, sans-serif; color: #fff; }
    canvas { display: block; }
    #hud {
      position: fixed; bottom: 20px; left: 50%; transform: translateX(-50%);
      display: flex; align-items: center; gap: 14px;
      background: rgba(12, 12, 18, 0.8); backdrop-filter: blur(10px);
      border: 1px solid rgba(255, 255, 255, 0.15);
      padding: 10px 18px; border-radius: 999px; font-size: 13px;
    }
    button {
      background: rgba(255, 77, 139, 0.25); border: 1px solid #ff4d8b;
      color: #ffe0eb; padding: 5px 14px; border-radius: 999px; cursor: pointer;
    }
    button:hover { background: rgba(255, 77, 139, 0.45); }
    input[type=range] { width: 200px; accent-color: #ff4d8b; cursor: pointer; }
  </style>
  <script type="importmap">
    {
      "imports": {
        "three": "https://unpkg.com",
        "three/addons/": "https://unpkg.com"
      }
    }
  </script>
</head>
<body>
  <div id="hud">
    <button id="replay">Replay 30s</button>
    <input id="slider" type="range" min="0" max="30" step="0.05" value="0" />
    <span id="timer">0.0s / 30.0s</span>
  </div>

  <script type="module">
    import * as THREE from 'three';
    import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

    const PHRASES = [
      "I love you", "Te amo", "Je t'aime", "Ich liebe dich", "Ti amo", "Eu te amo",
      "Я люблю тебя", "愛してる", "사랑해", "我爱你", "我愛你", "أحبك",
      "मैं तुमसे प्यार करता हूँ", "আমি তোমাকে ভালোবাসি", "میں تم سے پیار کرتا ہوں", "Seni seviyorum",
      "Kocham Cię", "Ik hou van jou", "Jag älskar dig", "Jeg elsker deg", "Jeg elsker dig",
      "Minä rakastan sinua", "Σ' αγαπώ", "אני אוהב אותך", "ฉันรักคุณ", "Anh yêu em",
      "Aku cinta kamu", "Mahal kita", "Nakupenda", "Ngiyakuthanda", "Ke a go rata",
      "Ina son ku", "Mo nifẹ rẹ", "A hụrụ m gị n'anya", "Mi amas vin", "Te iubesc",
      "Szeretlek", "Miluji tě", "Ľúbim ťa", "Volim te", "Ljubim te", "Обичам те",
      "Те сакам", "Јас те сакам", "Es tevi mīlu", "Aš tave myliu", "Ma armastan sind",
      "Ég elska þig", "Tá grá agam duit", "Rwy'n dy garu di", "Tha gaol agam ort",
      "T'estimo", "Maite zaitut", "Quérote", "Я тебе кохаю", "Я цябе кахаю",
      "მიყვარხარ", "Ես քեզ սիրում եմ", "Mən səni sevirəm", "Мен сені жақсы көремін",
      "Men seni sevaman", "Мен сени сүйөм", "Ман туро дӯст медорам", "Би чамд хайртай",
      "म तिमीलाई माया गर्छु", "මම ඔයාට ආදරෙයි", "நான் உன்னை காதலிக்கிறேன்", "నేను నిన్ను ప్రేమిస్తున్నాను",
      "ನಾನು ನಿನ್ನನ್ನು ಪ್ರೀತಿಸುತ್ತೇನೆ", "ഞാൻ നിന്നെ സ്നേഹിക്കുന്നു", "मी तुझ्यावर प्रेम करतो",
      "હું તને પ્રેમ કરું છું", "ਮੈਂ ਤੈਨੂੰ ਪਿਆਰ ਕਰਦਾ ਹਾਂ", "مە سېنى ياخشى كۆرىمەن",
      "زه تا سره مینه لرم", "دوستت دارم", "خۆشم دەوێیت", "ချစ်တယ်", "ខ្ញុំស្រឡាញ់អ្នក",
      "ຂ້ອຍຮັກເຈົ້າ", "ང་ཁྱོད་ལ་དགའ་པོ་ཡོད", "Аз ти се обяснявам в любов", "Inħobbok",
      "Ech hunn dech gär", "Ik hâld fan dy", "Mi te amo", "Amo-te", "Ti vogghiu beni",
      "T'amu", "M'agapás", "Ndagukunda", "Nkwagala", "Ndinokuda", "Ngiyakutsandza",
      "Ke a u rata", "Ek is lief vir jou", "Tiako ianao", "Aloha wau iā ʻoe",
      "Aroha ahau ki a koe", "Ou te alofa ia te oe", "ʻOku ou ʻofa atu", "Au domoni iko",
      "Saya cintakan awak", "Kulo tresno sampeyan", "Abdi bogoh ka anjeun",
      "Palangga ta ikaw", "Gihigugma ko ikaw", "Ay-ayaten ka", "Kaluguran daka",
      "Iniibig kita", "Мин сине яратам", "Эпӗ сана юрататӑп", "Со хьо веза"
    ];

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x030306);
    scene.fog = new THREE.FogExp2(0x030306, 0.04);

    const camera = new THREE.PerspectiveCamera(42, window.innerWidth / window.innerHeight, 0.1, 100);
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    document.body.appendChild(renderer.domElement);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.maxPolarAngle = Math.PI * 0.495;
    controls.enabled = false;

    const cols = 8, rows = Math.ceil(PHRASES.length / cols), cellW = 512, cellH = 64;
    const canvas = document.createElement('canvas');
    canvas.width = cols * cellW;
    canvas.height = rows * cellH;
    const ctx = canvas.getContext('2d');
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    PHRASES.forEach((txt, i) => {
      const cx = (i % cols) * cellW + cellW / 2;
      const cy = Math.floor(i / cols) * cellH + cellH / 2;
      ctx.font = '600 32px system-ui, sans-serif';
      ctx.shadowColor = 'rgba(255, 160, 195, 0.7)';
      ctx.shadowBlur = 10;
      ctx.fillStyle = '#ffffff';
      ctx.fillText(txt, cx, cy, cellW - 24);
    });

    const texture = new THREE.CanvasTexture(canvas);
    texture.colorSpace = THREE.SRGBColorSpace;

    const TOTAL = 23000;
    const quadGeo = new THREE.PlaneGeometry(0.36, 0.045);
    const uvOffsets = new Float32Array(TOTAL * 2);
    for (let i = 0; i < TOTAL; i++) {
      const pIdx = i % PHRASES.length;
      uvOffsets[i * 2] = (pIdx % cols) / cols;
      uvOffsets[i * 2 + 1] = 1.0 - (Math.floor(pIdx / cols) + 1) / rows;
    }
    quadGeo.setAttribute('aUvOffset', new THREE.InstancedBufferAttribute(uvOffsets, 2));

    const mat = new THREE.MeshBasicMaterial({
      map: texture, transparent: true, depthWrite: false,
      side: THREE.DoubleSide, blending: THREE.AdditiveBlending
    });
    mat.onBeforeCompile = (shader) => {
      shader.uniforms.uScale = { value: new THREE.Vector2(1 / cols, 1 / rows) };
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', '#include <common>\nattribute vec2 aUvOffset;\nuniform vec2 uScale;\nvarying vec2 vUv2;')
        .replace('#include <uv_vertex>', '#include <uv_vertex>\nvUv2 = uv * uScale + aUvOffset;');
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', '#include <common>\nvarying vec2 vUv2;')
        .replace('#include <map_fragment>', 'diffuseColor *= texture2D(map, vUv2);');
    };

    const flower = new THREE.InstancedMesh(quadGeo, mat, TOTAL);
    const mirror = new THREE.InstancedMesh(quadGeo, mat, TOTAL);
    flower.frustumCulled = mirror.frustumCulled = false;

    const items = [];
    const layers = 9;
    const petalsPerLayer = [4, 4, 4, 5, 5, 5, 6, 6, 6];
    let ptr = 0;

    for (let l = 0; l < layers; l++) {
      const count = petalsPerLayer[l], lr = l / (layers - 1);
      for (let p = 0; p < count; p++) {
        const angle = (p / count) * Math.PI * 2 + l * 1.15;
        for (let q = 0; q < 400; q++, ptr++) {
          const c = new THREE.Color('#ffd6e0').lerp(new THREE.Color('#ff4d8b'), lr);
          items.push({
            type: 'petal', u: Math.random() * 2 - 1, v: Math.pow(Math.random(), 0.85),
            l, p, count, angle, color: c, seed: Math.random(),
            scatter: new THREE.Vector3((Math.random() - 0.5) * 9, Math.random() * 7 + 0.5, (Math.random() - 0.5) * 9)
          });
        }
      }
    }
    while (ptr < TOTAL) {
      const isStem = ptr < 18800;
      const isCenter = !isStem && ptr < 20400;
      const c = isStem ? new THREE.Color('#38b000') : (isCenter ? new THREE.Color('#ffc777') : new THREE.Color('#52b788'));
      items.push({
        type: isStem ? 'stem' : (isCenter ? 'center' : 'leaf'),
        idx: ptr, u: Math.random() * 2 - 1, v: Math.random(),
        angle: Math.random() * Math.PI * 2, color: c, seed: Math.random(),
        scatter: new THREE.Vector3((Math.random() - 0.5) * 7, Math.random() * 6, (Math.random() - 0.5) * 7)
      });
      ptr++;
    }

    items.forEach((it, i) => {
      flower.setColorAt(i, it.color);
      mirror.setColorAt(i, it.color.clone().multiplyScalar(0.3));
    });
    flower.instanceColor.needsUpdate = mirror.instanceColor.needsUpdate = true;
    scene.add(flower, mirror);

    const grid = new THREE.PolarGridHelper(14, 16, 8, 64, 0x181826, 0x0e0e18);
    scene.add(grid);

    const smooth = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
    const dummy = new THREE.Object3D(), mDummy = new THREE.Object3D(), look = new THREE.Vector3();
    let elapsed = 0, orbitActive = false;

    const slider = document.getElementById('slider');
    const timer = document.getElementById('timer');
    document.getElementById('replay').onclick = () => { elapsed = 0; orbitActive = false; controls.enabled = false; };
    slider.oninput = (e) => { elapsed = parseFloat(e.target.value); if (elapsed < 30) { orbitActive = false; controls.enabled = false; } };

    function update(t, now) {
      const stemH = THREE.MathUtils.lerp(0.55, 3.1, smooth(4.5, 10, t));
      const leafG = smooth(5.5, 10.2, t);
      const centerG = smooth(18.5, 23, t);
      const sway = smooth(23, 25.5, t);
      const topY = stemH;

      for (let i = 0; i < TOTAL; i++) {
        const it = items[i];
        let pos = new THREE.Vector3(), norm = new THREE.Vector3(0, 1, 0), sc = 1;

        if (it.type === 'stem') {
          const y = it.v * stemH;
          const bx = Math.sin(it.v * 2.6) * 0.2;
          const r = THREE.MathUtils.lerp(0.11, 0.075, it.v);
          pos.set(bx + Math.cos(it.angle) * r, y, Math.sin(it.angle) * r);
          norm.set(Math.cos(it.angle), 0.1, Math.sin(it.angle)).normalize();
          sc = smooth(0, 2.5, t + it.seed * 1.5);
        } else if (it.type === 'center') {
          const r = Math.sqrt((it.idx % 1600) / 1600) * 0.48 * (0.35 + 0.65 * centerG);
"""
