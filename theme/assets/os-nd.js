/* Osinty's evidence board in 3D (needs nd-stage.js). OSND.board(el, state, onPick) -> { update(state), dispose() }.
   state (object or JSON text) = {
     cards:   [{ id, title, sub, src, grade, off }]     evidence pinned on the cork; off = it can't be used: it lies on the desk
     claims:  [{ id, text, n, strength 0..1, word }]    conclusions: they hang from their strings, level when well held,
                                                        lower and crooked when weak, flat on the desk with nothing to hold them
     strings: [{ from, to, strength 0..1 }]             red string from evidence to conclusion: thick and tight, or thin and slack
     threads: [[a, b]]                                  brass thread: this find led to that one
     focus:   id of the card to lift }
   onPick(kind "card"|"claim", id). The element's .nd-still gets the same board as a flat drawing (no WebGL, print).
   Everything the board shows is also written in the page: the caller lists claims, strengths and reasons as text. */
(function () {
  if (window.OSND) return;
  var FONT = '"Special Elite", "Courier New", monospace', MONO = '"IBM Plex Mono", monospace';
  var TINT = { web: '#f6efdc', social: '#f3e2cf', records: '#eee9d2', whois: '#e3e7dc', archive: '#ebdfc4', image: '#fbf8f0' };
  function parse(s) { return typeof s === 'string' ? JSON.parse(s) : s; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function wrap(g, text, w, max) {
    var out = [], line = '';
    String(text || '').split(/\s+/).forEach(function (word) {
      while (g.measureText(word).width > w) { var cut = word.length; while (cut > 1 && g.measureText(word.slice(0, cut)).width > w) cut--; if (line) { out.push(line); line = ''; } out.push(word.slice(0, cut)); word = word.slice(cut); }
      var next = line ? line + ' ' + word : word;
      if (g.measureText(next).width > w && line) { out.push(line); line = word; } else line = next;
    });
    if (line) out.push(line);
    if (out.length > max) { out = out.slice(0, max); out[max - 1] = out[max - 1].replace(/.{2}$/, '') + '…'; }
    return out;
  }
  /* where everything goes: rows of cards on the cork, conclusions below it */
  function plan(state, small) {
    var n = Math.max(1, state.cards.length), cols = small ? Math.min(3, Math.max(2, Math.ceil(n / 3))) : n <= 4 ? Math.max(3, n) : n <= 10 ? Math.ceil(n / 2) : Math.ceil(n / 3);
    if (small && n > 9) cols = 4;
    var rows = Math.ceil(n / cols), m = Math.max(1, state.claims.length), claimCols = small ? Math.min(2, m) : m;
    var W = Math.max(cols * 2.05 + 0.5, Math.min(claimCols, 4) * 2.3 + 0.3), k = Math.max(1, Math.min(1.36, (W - 0.4) / cols / 1.95)), H = rows * 1.62 * k + 0.5;
    return { cols: cols, rows: rows, k: k, W: W, H: H, claimCols: claimCols, claimRows: Math.ceil(m / claimCols),
      card: function (i) {
        var r = Math.floor(i / cols), inRow = r === rows - 1 ? n - r * cols : cols, step = (W - 0.4) / cols;
        return [((i % cols) - (inRow - 1) / 2) * step + ((i * 37) % 7 - 3) * 0.025, H - 0.95 * k - r * 1.62 * k + ((i * 53) % 5 - 2) * 0.03, ((i * 29) % 9 - 4) * 0.012];
      },
      claim: function (i) {
        var r = Math.floor(i / claimCols), inRow = Math.min(claimCols, m - r * claimCols), step = Math.min(2.7, (W + 0.3) / claimCols);
        return [((i % claimCols) - (inRow - 1) / 2) * step, r];
      } };
  }

  /* ---------------------------------------------------------------- the flat version */
  function still(state) {
    var small = false, p = plan(state, small), S = 92, w = (p.W + 0.8) * S, top = 24, boardH = p.H * S, h = top + boardH + 190 * p.claimRows + 20, at = {}, out = [];
    function X(x) { return w / 2 + x * S; }
    out.push('<rect x="' + (X(-p.W / 2) - 10) + '" y="' + (top - 10) + '" width="' + (p.W * S + 20) + '" height="' + (boardH + 20) + '" rx="6" fill="#4a3322"/><rect x="' + X(-p.W / 2) + '" y="' + top + '" width="' + p.W * S + '" height="' + boardH + '" fill="#bd9361"/>');
    state.cards.forEach(function (c, i) { var q = p.card(i); at[c.id] = [X(q[0]), top + boardH - q[1] * S - 58 * p.k, q[2]]; });
    var claimAt = {};
    state.claims.forEach(function (c, i) { var q = p.claim(i); claimAt[c.id] = [X(q[0]), top + boardH + 44 + q[1] * 180 + (1 - c.strength) * 54]; });
    (state.threads || []).forEach(function (t) { var a = at[t[0]], b = at[t[1]]; if (a && b) out.push('<path d="M' + a[0] + ' ' + a[1] + ' Q' + (a[0] + b[0]) / 2 + ' ' + (Math.max(a[1], b[1]) + 16) + ' ' + b[0] + ' ' + b[1] + '" fill="none" stroke="#e3b55c" stroke-width="1.6"/>'); });
    state.cards.forEach(function (c) {
      var a = at[c.id];
      out.push('<g transform="translate(' + a[0] + ' ' + a[1] + ') rotate(' + (-a[2] * 57) + ') scale(' + p.k + ')" opacity="' + (c.off ? 0.35 : 1) + '"><rect x="-78" y="-10" width="156" height="116" fill="' + (TINT[c.src] || '#f6efdc') + '"/><foreignObject x="-72" y="2" width="144" height="100"><div xmlns="http://www.w3.org/1999/xhtml" style="font:12px/1.25 ' + FONT.replace(/"/g, "'") + ';color:#221c16;overflow:hidden;height:98px"><b style="font:600 10px ' + MONO.replace(/"/g, "'") + '">' + esc(c.sub) + (c.grade ? ' · ' + esc(c.grade) : '') + '</b><br/>' + esc(c.title) + '</div></foreignObject><circle r="5" fill="#c0262d"/></g>');
    });
    state.strings.forEach(function (s) {
      var a = at[s.from], b = claimAt[s.to]; if (!a || !b) return;
      out.push('<path d="M' + a[0] + ' ' + a[1] + ' Q' + (a[0] + b[0]) / 2 + ' ' + ((a[1] + b[1]) / 2 + (1 - s.strength) * 60) + ' ' + b[0] + ' ' + b[1] + '" fill="none" stroke="#c0262d" stroke-width="' + (1 + s.strength * 4) + '"' + (s.strength < 0.4 ? ' stroke-dasharray="5 4"' : '') + '/>');
    });
    state.claims.forEach(function (c) {
      var b = claimAt[c.id];
      out.push('<g transform="translate(' + b[0] + ' ' + b[1] + ') rotate(' + (c.strength ? (1 - c.strength) * 9 : 0) + ')"><rect x="-104" y="0" width="208" height="106" fill="#fffaf0" stroke="#8f1d21" stroke-width="2"/><foreignObject x="-96" y="8" width="192" height="94"><div xmlns="http://www.w3.org/1999/xhtml" style="font:12px/1.3 ' + FONT.replace(/"/g, "'") + ';color:#221c16;height:92px;overflow:hidden"><b style="color:#8f1d21">' + esc(c.word) + '</b><br/>' + esc(c.text) + '</div></foreignObject></g>');
    });
    return '<svg viewBox="0 0 ' + w + ' ' + h + '" aria-hidden="true" style="width:100%;height:100%">' + out.join('') + '</svg>';
  }

  /* ---------------------------------------------------------------- the 3D version */
  function board(el, given, onPick) {
    var state = parse(given), live = null, flat = el.querySelector('.nd-still');
    function drawFlat() { if (flat) flat.innerHTML = still(state); }
    drawFlat();
    var stage = window.ND && ND.stage(el, { fov: 32, camera: [0, 1, 12], look: [0, 0, 0], build: function (ctx) { live = build(ctx); return live; } });
    var handle = {
      update: function (s) { state = parse(s); drawFlat(); if (live) { live.set(state); if (stage) stage.redraw(); } },
      dispose: function () { if (stage) stage.dispose(); live = null; }
    };

    function build(ctx) {
      var T = ctx.THREE, scene = ctx.scene, cam = ctx.camera, R = ctx.renderer, small = ctx.small;
      R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap;
      R.toneMapping = T.ACESFilmicToneMapping; R.toneMappingExposure = 1.12;
      var root = new T.Group(), room = new T.Group(), P, cards = {}, claims = {}, strings = [], threads = [], busy = true, seen = '';
      scene.add(root); root.add(room);
      var hemi = new T.HemisphereLight(0xfff1dc, 0x4a3a30, 1.05), key = new T.SpotLight(0xffe2b4, 170, 40, 0.75, 0.55, 1.6), rim = new T.DirectionalLight(0xa9c4e0, 0.55);
      key.castShadow = true; key.shadow.mapSize.set(small ? 1024 : 2048, small ? 1024 : 2048); key.shadow.bias = -0.0006; key.shadow.normalBias = 0.02; key.shadow.radius = 4;
      rim.position.set(-6, 3, 5); root.add(hemi, key, key.target, rim);
      var brass = new T.MeshStandardMaterial({ color: 0xc99a45, metalness: 0.75, roughness: 0.35 }), wood = new T.MeshStandardMaterial({ map: grain('#5a3b25', '#3b2415'), roughness: 0.62 }),
        red = new T.MeshStandardMaterial({ color: 0xc0262d, roughness: 0.6 }), pinMat = new T.MeshStandardMaterial({ color: 0xd2333a, roughness: 0.25, metalness: 0.1 }),
        goldThread = new T.MeshStandardMaterial({ color: 0xd9a94e, roughness: 0.45, metalness: 0.4 });

      function sheet(w, h, draw) {
        var c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
        var t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = Math.min(8, R.capabilities.getMaxAnisotropy()); return t;
      }
      function rnd(i) { var x = Math.sin(i * 127.1) * 43758.5453; return x - Math.floor(x); }
      function grain(a, b) {
        var t = sheet(512, 256, function (g, w, h) {
          g.fillStyle = a; g.fillRect(0, 0, w, h);
          for (var i = 0; i < 90; i++) { g.strokeStyle = b; g.globalAlpha = 0.12 + rnd(i) * 0.25; g.lineWidth = 0.6 + rnd(i + 9) * 2; g.beginPath(); var y = rnd(i + 3) * h; g.moveTo(0, y); g.bezierCurveTo(w * 0.3, y + rnd(i) * 16 - 8, w * 0.7, y - rnd(i + 5) * 16 + 8, w, y); g.stroke(); }
        });
        t.wrapS = t.wrapT = T.RepeatWrapping; return t;
      }
      function cork() {
        var t = sheet(512, 512, function (g, w, h) {
          g.fillStyle = '#bd9361'; g.fillRect(0, 0, w, h);
          for (var i = 0; i < 5200; i++) { g.fillStyle = ['#8d6438', '#d9b482', '#a77b4a', '#caa06c', '#6f4c29'][i % 5]; g.globalAlpha = 0.16 + rnd(i) * 0.4; var s = 1 + rnd(i + 2) * 4.5; g.fillRect(rnd(i + 11) * w, rnd(i + 7.7) * h, s, s * (0.5 + rnd(i + 1))); }
        });
        t.wrapS = t.wrapT = T.RepeatWrapping; return t;
      }
      function motif(g, src, x, y, w, h) {   // a small drawn picture per kind of source, never a real photo
        g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.fillStyle = '#d8ccb2'; g.fillRect(x, y, w, h); g.translate(x, y); g.lineWidth = 5;
        if (src === 'image') { g.fillStyle = '#9db2bb'; g.fillRect(0, 0, w, h * 0.6); g.fillStyle = '#7d6a4f'; g.beginPath(); g.moveTo(0, h); g.lineTo(0, h * 0.55); g.lineTo(w * 0.3, h * 0.28); g.lineTo(w * 0.52, h * 0.6); g.lineTo(w * 0.72, h * 0.38); g.lineTo(w, h * 0.68); g.lineTo(w, h); g.fill(); g.fillStyle = '#f0d58a'; g.beginPath(); g.arc(w * 0.8, h * 0.2, h * 0.1, 0, 7); g.fill(); }
        else if (src === 'social') { g.fillStyle = '#6b5b4b'; g.beginPath(); g.arc(w / 2, h * 0.4, h * 0.2, 0, 7); g.fill(); g.beginPath(); g.ellipse(w / 2, h * 1.02, h * 0.4, h * 0.36, 0, 0, 7); g.fill(); }
        else if (src === 'whois') { g.strokeStyle = '#4c5d52'; g.beginPath(); g.arc(w / 2, h / 2, h * 0.34, 0, 7); g.moveTo(w / 2 - h * 0.34, h / 2); g.lineTo(w / 2 + h * 0.34, h / 2); g.stroke(); g.beginPath(); g.ellipse(w / 2, h / 2, h * 0.15, h * 0.34, 0, 0, 7); g.stroke(); }
        else if (src === 'archive') { g.strokeStyle = '#6b4f2c'; g.beginPath(); g.arc(w / 2, h / 2, h * 0.34, 0, 7); g.moveTo(w / 2, h * 0.3); g.lineTo(w / 2, h / 2); g.lineTo(w / 2 + h * 0.16, h * 0.6); g.stroke(); }
        else { g.fillStyle = '#7a6a52'; for (var i = 0; i < 5; i++) g.fillRect(w * 0.08, h * (0.14 + i * 0.16), w * (src === 'records' ? 0.3 : 0.5 + 0.34 * rnd(i + 4)), 6); if (src === 'records') for (i = 0; i < 5; i++) g.fillRect(w * 0.48, h * (0.14 + i * 0.16), w * (0.2 + 0.24 * rnd(i)), 6); }
        g.restore();
      }
      function cardSheet(c) {
        return sheet(420, 340, function (g, w, h) {
          g.fillStyle = TINT[c.src] || '#f6efdc'; g.fillRect(0, 0, w, h);
          for (var i = 0; i < 240; i++) { g.fillStyle = i % 2 ? '#c9b791' : '#fff'; g.globalAlpha = 0.18; g.fillRect(rnd(i) * w, rnd(i + 3) * h, 2, 2); }
          g.globalAlpha = 1; motif(g, c.src, 22, 34, w - 44, 72);
          g.fillStyle = '#4a3a24'; g.font = '600 25px ' + MONO; g.fillText(String(c.sub || '').slice(0, 24), 22, 138);
          g.fillStyle = '#0d0906'; g.font = '37px ' + FONT;
          wrap(g, c.title, w - 40, c.grade ? 4 : 5).forEach(function (l, k) { g.fillText(l, 22, 182 + k * 39); g.fillText(l, 22.6, 182 + k * 39); });
          if (c.grade) { g.save(); g.translate(w - 56, h - 52); g.rotate(-0.16); g.strokeStyle = g.fillStyle = '#8f1d21'; g.lineWidth = 4; g.beginPath(); g.arc(0, 0, 36, 0, 7); g.stroke(); g.font = '700 32px ' + MONO; g.textAlign = 'center'; g.fillText(c.grade, 0, 11); g.restore(); }
          if (c.off) { g.save(); g.translate(w / 2, h / 2); g.rotate(-0.3); g.fillStyle = 'rgba(246,239,220,.8)'; g.fillRect(-170, -34, 340, 62); g.strokeStyle = g.fillStyle = '#8f1d21'; g.lineWidth = 5; g.strokeRect(-170, -34, 340, 62); g.font = '40px ' + FONT; g.textAlign = 'center'; g.fillText(state.offWord || 'UNUSABLE', 0, 12); g.restore(); }
        });
      }
      function claimSheet(c) {
        return sheet(520, 300, function (g, w, h) {
          g.fillStyle = '#fffaf0'; g.fillRect(0, 0, w, h); g.fillStyle = c.strength >= 0.75 ? '#2f6b46' : c.strength >= 0.5 ? '#8a5f14' : '#8f1d21'; g.fillRect(0, 0, w, 62);
          g.fillStyle = '#fffaf0'; g.font = '34px ' + FONT; g.fillText((c.n ? c.n + ' · ' : '') + c.word, 24, 44);
          g.fillStyle = '#0d0906'; g.font = '40px ' + FONT; wrap(g, c.text, w - 44, 4).forEach(function (l, k) { g.fillText(l, 24, 114 + k * 48); g.fillText(l, 24.7, 114 + k * 48); });
        });
      }
      function paper(w, h, map, bend) {
        var geo = new T.PlaneGeometry(w, h, 8, 6), p = geo.attributes.position;
        for (var i = 0; i < p.count; i++) { var x = p.getX(i) / w, y = p.getY(i) / h; p.setZ(i, bend * (x * x * 1.4 + Math.pow(Math.max(0, 0.3 - y), 2) * 1.8)); }
        geo.computeVertexNormals();
        var m = new T.Mesh(geo, new T.MeshStandardMaterial({ map: map, roughness: 0.86, side: T.DoubleSide })); m.material.toneMapped = false; m.castShadow = m.receiveShadow = true; return m;
      }
      function pin() {
        var g = new T.Group(), a = new T.Mesh(new T.SphereGeometry(0.075, 16, 12), pinMat), b = new T.Mesh(new T.CylinderGeometry(0.035, 0.055, 0.12, 12), pinMat);
        a.position.z = 0.17; b.rotation.x = Math.PI / 2; b.position.z = 0.08; a.castShadow = true; g.add(a, b); return g;
      }
      function box(w, h, d, mat, x, y, z) { var m = new T.Mesh(new T.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; room.add(m); return m; }
      function drop(o) { o.traverse(function (m) { if (m.geometry) m.geometry.dispose(); if (m.material && m.material.map && m.material.map.isCanvasTexture && m.userData.own !== false) m.material.map.dispose(); }); if (o.parent) o.parent.remove(o); }

      function furnish() {   // cork, frame, picture light, desk
        while (room.children.length) { var o = room.children[0]; room.remove(o); o.traverse(function (m) { if (m.geometry) m.geometry.dispose(); }); }
        var tex = cork(); tex.repeat.set(P.W / 3, P.H / 3);
        box(P.W, P.H, 0.12, new T.MeshStandardMaterial({ map: tex, roughness: 0.95 }), 0, P.H / 2, -0.06);
        box(P.W + 0.44, 0.22, 0.3, wood, 0, P.H + 0.11, 0); box(P.W + 0.44, 0.22, 0.3, wood, 0, -0.11, 0);
        box(0.22, P.H + 0.44, 0.3, wood, -P.W / 2 - 0.11, P.H / 2, 0); box(0.22, P.H + 0.44, 0.3, wood, P.W / 2 + 0.11, P.H / 2, 0);
        [-0.75, 0.75].forEach(function (x) { var a = new T.Mesh(new T.TorusGeometry(0.42, 0.03, 8, 20, Math.PI / 2), brass); a.position.set(x, P.H + 0.2, 0.05); a.rotation.y = -Math.PI / 2; room.add(a); });
        var shade = new T.Mesh(new T.CylinderGeometry(0.17, 0.17, 2.6, 24, 1, true, Math.PI * 0.15, Math.PI * 1.3), new T.MeshStandardMaterial({ color: 0xc99a45, metalness: 0.75, roughness: 0.3, side: T.DoubleSide }));
        shade.rotation.z = Math.PI / 2; shade.position.set(0, P.H + 0.66, 0.5); room.add(shade);
        var bulb = new T.Mesh(new T.CylinderGeometry(0.06, 0.06, 2.3, 12), new T.MeshBasicMaterial({ color: 0xfff0c8 })); bulb.rotation.z = Math.PI / 2; bulb.position.copy(shade.position); room.add(bulb);
        deskY = -1.55 * P.claimRows - 1.35;
        var top = box(P.W + 1.1, 0.2, 3.1, wood, 0, deskY - 0.1, 1.25); top.castShadow = false;
        var glass = new T.Group(), ring = new T.Mesh(new T.TorusGeometry(0.42, 0.05, 12, 36), brass), grip = new T.Mesh(new T.CylinderGeometry(0.06, 0.075, 0.85, 14), wood),
          lens = new T.Mesh(new T.CircleGeometry(0.4, 32), new T.MeshPhysicalMaterial({ color: 0xdfeef2, transparent: true, opacity: 0.22, roughness: 0.05 }));
        grip.position.y = -0.86; glass.add(ring, lens, grip); glass.traverse(function (m) { m.castShadow = true; }); lens.castShadow = false;
        glass.rotation.set(-Math.PI / 2, 0, 0.9); glass.position.set(P.W / 2 - 0.15, deskY + 0.07, 2.35); room.add(glass);
        key.position.set(P.W * 0.18, P.H + 4.2, 6.6); key.target.position.set(0, P.H * 0.32, 0);
      }
      var deskY = -3;

      function string(mat) {
        var m = new T.Mesh(new T.BufferGeometry(), mat); m.castShadow = true; root.add(m); return m;
      }
      function hang(mesh, a, b, sag, r) {
        var mid = a.clone().add(b).multiplyScalar(0.5); mid.y -= sag; mid.z += 0.12 + sag * 0.25;
        mesh.geometry.dispose(); mesh.geometry = new T.TubeGeometry(new T.QuadraticBezierCurve3(a, mid, b), 22, r, 6, false);
      }

      function set(s) {
        var shape = [s.cards.length, s.claims.length].join('/');
        P = plan(s, small);
        if (shape !== seen) { furnish(); seen = shape; fit(); }
        sync(cards, s.cards, function (c) { return [c.title, c.sub, c.grade, c.off].join('|'); }, function (c) {
          var g = new T.Group(), p = paper(1.72, 1.39, cardSheet(c), 0.1), k = pin(); p.position.y = -0.55; p.userData.pick = ['card', c.id]; k.position.z = 0.02; g.add(p, k); g.userData = { sheet: p, pin: k }; ctx.pickables.push(p); return g;
        });
        sync(claims, s.claims, function (c) { return [c.text, c.word, c.n, c.strength].join('|'); }, function (c) {
          var g = new T.Group(), p = paper(2.2, 1.27, claimSheet(c), 0.05), k = pin(); p.position.y = -0.6; p.userData.pick = ['claim', c.id]; g.add(p, k); g.userData = { sheet: p, pin: k }; ctx.pickables.push(p); return g;
        });
        s.cards.forEach(function (c, i) {
          var o = cards[c.id], q = P.card(i), up = s.focus === c.id ? 0.42 : 0;
          o.userData.pin.visible = !c.off; o.scale.setScalar(P.k);
          o.userData.to = c.off ? { x: q[0] * 0.8, y: deskY + 0.05 + i * 0.012, z: 0.95, rx: -Math.PI / 2, rz: q[2] * 9 } : { x: q[0], y: q[1] + 0.62 * P.k, z: 0.03 + up, rx: 0, rz: q[2] };
        });
        var lying = s.claims.filter(function (c) { return !(c.strength > 0); }).map(function (c) { return c.id; });   // side by side on the desk, smaller when there are many
        var room1 = (P.W + 0.5) / Math.max(1, lying.length), small = Math.min(1, room1 / 2.3);
        s.claims.forEach(function (c, i) {
          var q = P.claim(i), held = c.strength > 0, base = -0.75 - q[1] * 1.55;
          claims[c.id].userData.to = held ? { x: q[0], y: base - (1 - c.strength) * 0.55, z: 0.62, rx: 0, rz: (i % 2 ? 1 : -1) * Math.max(0, 0.8 - c.strength) * 0.42 }
            : { x: lying.length === 1 ? q[0] : (lying.indexOf(c.id) - (lying.length - 1) / 2) * room1, y: deskY + 0.78 * small, z: 0.75, rx: -0.95, rz: (i % 2 ? 1 : -1) * 0.05 };
          claims[c.id].userData.pin.visible = held; claims[c.id].scale.setScalar(held ? 1 : small);
        });
        strings.concat(threads).forEach(function (x) { x.mesh.geometry.dispose(); root.remove(x.mesh); });
        strings = s.strings.filter(function (x) { return cards[x.from] && claims[x.to]; }).map(function (x) { return { a: x.from, b: x.to, s: x.strength, mesh: string(red) }; });
        threads = (s.threads || []).filter(function (x) { return cards[x[0]] && cards[x[1]]; }).map(function (x) { return { a: x[0], b: x[1], mesh: string(goldThread) }; });
        busy = true;
      }
      function sync(map, list, hash, make) {
        var keep = {};
        list.forEach(function (c) {
          keep[c.id] = 1; var h = hash(c), old = map[c.id];
          if (old && old.userData.hash === h) return;
          var g = make(c); g.userData.hash = h;
          if (old) { ['position', 'rotation'].forEach(function (k) { g[k].copy(old[k]); }); remove(old); } else { g.position.set(0, -1, 5); g.userData.fresh = true; }
          map[c.id] = g; root.add(g);
        });
        Object.keys(map).forEach(function (k) { if (!keep[k]) { remove(map[k]); delete map[k]; } });
      }
      function remove(g) { var i = ctx.pickables.indexOf(g.userData.sheet); if (i >= 0) ctx.pickables.splice(i, 1); drop(g); }

      function fit() {   // the whole board and the desk in view, whatever the shape of the element
        if (!P) return;
        var top = P.H + 0.95, low = deskY - 0.35, tan = Math.tan(cam.fov * Math.PI / 360), w = P.W + 1.35, need = Math.max((top - low) / 2 / tan, w / 2 / tan / cam.aspect);
        home = [0, (top + low) / 2, need + 1.9]; aim = (top + low) / 2; place(0);
      }
      var home = [0, 0, 12], aim = 0;
      function place(t) { cam.position.set(Math.sin(t * 0.22) * home[2] * 0.075 + home[2] * 0.05, home[1] + 0.7 + Math.sin(t * 0.17) * 0.18, home[2]); cam.lookAt(0, aim, 0.2); }
      var va = new T.Vector3(), vb = new T.Vector3();
      function tip(o, from) { return from.set(0, 0, 0.13).applyEuler(o.rotation).add(o.position); }
      function step(dt) {
        var k = ctx.still ? 1 : 1 - Math.exp(-dt * 6), move = 0;
        [cards, claims].forEach(function (m) { Object.keys(m).forEach(function (id) {
          var o = m[id], t = o.userData.to; if (!t) return;
          ['x', 'y', 'z'].forEach(function (ax) { var d = t[ax] - o.position[ax]; move = Math.max(move, Math.abs(d)); o.position[ax] += d * k; });
          var dx = t.rx - o.rotation.x, dz = t.rz - o.rotation.z; move = Math.max(move, Math.abs(dx), Math.abs(dz)); o.rotation.x += dx * k; o.rotation.z += dz * k;
        }); });
        strings.forEach(function (x) { hang(x.mesh, tip(cards[x.a], va).clone(), tip(claims[x.b], vb).clone(), 0.04 + (1 - x.s) * 0.75, 0.011 + x.s * 0.03); });
        threads.forEach(function (x) { hang(x.mesh, tip(cards[x.a], va).clone(), tip(cards[x.b], vb).clone(), 0.1, 0.011); });
        busy = move > 0.002;
      }
      set(state);
      function mood() { var dark = document.documentElement.getAttribute('data-theme') === 'dark' || (document.documentElement.getAttribute('data-theme') !== 'light' && matchMedia('(prefers-color-scheme: dark)').matches); hemi.intensity = dark ? 0.75 : 1.25; if (stage) stage.redraw(); }
      var watch = new MutationObserver(mood); watch.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] }); mood();
      if (document.fonts && document.fonts.load) Promise.all([document.fonts.load('30px "Special Elite"'), document.fonts.load('600 21px "IBM Plex Mono"')]).then(function () {   // the sheets are drawn again once the typewriter font is there
        if (!live) return; [cards, claims].forEach(function (m) { Object.keys(m).forEach(function (id) { m[id].userData.hash = ''; }); }); set(state); if (stage) stage.redraw();
      });
      return {
        set: set,
        frame: function (t, dt) { if (busy) step(dt); if (!ctx.still) place(t); },
        pick: function (o) { while (o && !o.userData.pick) o = o.parent; if (o && onPick) onPick(o.userData.pick[0], o.userData.pick[1]); },
        resize: function () { fit(); if (ctx.still) busy = true; },
        dispose: function () { watch.disconnect(); live = null; }
      };
    }
    return handle;
  }
  window.OSND = { board: board, still: still };
})();
