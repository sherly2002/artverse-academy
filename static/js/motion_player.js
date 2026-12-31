/* =====================================================================
   ARTVERSE Motion Video Teaching Player
   Real-time HTML5 Canvas animated whiteboard that draws EVERY lesson
   step stroke-by-stroke like a friendly kids' art teacher!
   Includes: Play/Pause, Replay, Speed (0.5x / 1x / 1.5x), Scrubbing,
   Live Tamil + English subtitle captions, Wrong vs Right split demo,
   and optional Voice Narration (Web Speech API).
   ===================================================================== */

window.AV = window.AV || {};

AV.motion = {
  _raf: null,
  _speechActive: false,

  stop() {
    if (AV.motion._raf) {
      cancelAnimationFrame(AV.motion._raf);
      AV.motion._raf = null;
    }
    if (typeof window.speechSynthesis !== "undefined") {
      try { window.speechSynthesis.cancel(); } catch (_) {}
    }
    AV.motion._speechActive = false;
  },

  speak(text, btnEl) {
    if (typeof window.speechSynthesis === "undefined") {
      AV.toast("Voice narration is not supported in this browser.", "error");
      return;
    }
    if (AV.motion._speechActive) {
      window.speechSynthesis.cancel();
      AV.motion._speechActive = false;
      if (btnEl) btnEl.textContent = "🔊 கேளுங்க (Listen)";
      return;
    }
    try {
      window.speechSynthesis.cancel();
      const utter = new SpeechSynthesisUtterance(text);
      const voices = window.speechSynthesis.getVoices() || [];
      const taVoice = voices.find((v) => v.lang && v.lang.toLowerCase().startsWith("ta"));
      if (taVoice) {
        utter.voice = taVoice;
        utter.lang = taVoice.lang;
      } else {
        utter.lang = "en-IN";
      }
      utter.rate = 0.9;
      utter.pitch = 1.05;
      utter.onend = () => {
        AV.motion._speechActive = false;
        if (btnEl) btnEl.textContent = "🔊 கேளுங்க (Listen)";
      };
      utter.onerror = () => {
        AV.motion._speechActive = false;
        if (btnEl) btnEl.textContent = "🔊 கேளுங்க (Listen)";
      };
      AV.motion._speechActive = true;
      if (btnEl) btnEl.textContent = "⏹ நிறுத்து (Stop)";
      window.speechSynthesis.speak(utter);
    } catch (_) {
      AV.toast("Unable to play voice narration here.", "error");
    }
  },

  _pickScene(plateKey, stepOrder, lessonTitle) {
    const t = `${plateKey || ""} ${lessonTitle || ""}`.toLowerCase();
    if (stepOrder === 1) return "materials";
    if (stepOrder === 4) return "wrong_vs_right";
    if (stepOrder === 5) return "finish_polish";
    if (t.includes("eye")) return "eye";
    if (t.includes("loomis") || t.includes("portrait") || t.includes("face") || t.includes("head") || t.includes("nose") || t.includes("lip") || t.includes("ear")) return "loomis";
    if (t.includes("perspective") || t.includes("architect")) return "perspective";
    if (t.includes("watercolor") || t.includes("gouache") || t.includes("wash") || t.includes("ink_wash")) return "watercolor";
    if (t.includes("color") || t.includes("colour") || t.includes("acrylic") || t.includes("oil") || t.includes("pastel") || t.includes("tempera")) return "color";
    if (t.includes("mandala") || t.includes("rangoli") || t.includes("warli") || t.includes("madhubani") || t.includes("zentangle") || t.includes("folk") || t.includes("doodle")) return "mandala";
    if (t.includes("gesture") || t.includes("figure") || t.includes("anatomy") || t.includes("animal") || t.includes("fashion")) return "gesture";
    if (t.includes("digital") || t.includes("concept") || t.includes("game") || t.includes("anime") || t.includes("manga") || t.includes("comic") || t.includes("vector") || t.includes("pixel")) return "layers";
    if (t.includes("sculpture") || t.includes("clay") || t.includes("pottery")) return "sculpture";
    if (t.includes("form") || t.includes("shape") || t.includes("cube") || t.includes("cylinder") || t.includes("cone")) return "forms";
    if (t.includes("composition") || t.includes("landscape") || t.includes("still")) return "composition";
    if (t.includes("line") || t.includes("calligraphy") || t.includes("lettering") || t.includes("pen") || t.includes("ink") || t.includes("graphite")) return "line";
    return "sphere";
  },

  _drawPaper(ctx, W, H) {
    ctx.fillStyle = "#faf8f2";
    ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = "#ebe7dc";
    ctx.lineWidth = 1;
    for (let x = 24; x < W; x += 32) {
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
    }
    for (let y = 24; y < H; y += 32) {
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
    }
    ctx.strokeStyle = "#1b1b1b";
    ctx.lineWidth = 1.5;
    ctx.strokeRect(10, 10, W - 20, H - 20);
  },

  _drawPencil(ctx, x, y, angle = -0.65) {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(angle);
    // Soft shadow
    ctx.fillStyle = "rgba(0,0,0,0.12)";
    ctx.fillRect(8, 3, 56, 7);
    // Tip
    ctx.beginPath();
    ctx.moveTo(0, 0); ctx.lineTo(14, -5); ctx.lineTo(14, 5); ctx.closePath();
    ctx.fillStyle = "#e8c89e"; ctx.fill();
    ctx.beginPath();
    ctx.moveTo(0, 0); ctx.lineTo(5, -2); ctx.lineTo(5, 2); ctx.closePath();
    ctx.fillStyle = "#111"; ctx.fill();
    // Body
    ctx.fillStyle = "#1e1e1e";
    ctx.fillRect(14, -5, 42, 10);
    ctx.fillStyle = "#d9d4c7";
    ctx.fillRect(56, -5, 6, 10);
    ctx.fillStyle = "#cf8c82";
    ctx.fillRect(62, -4.5, 7, 9);
    ctx.restore();
  },

  _seg(p, a, b) {
    if (p <= a) return 0;
    if (p >= b) return 1;
    return (p - a) / (b - a);
  },

  _partialLine(ctx, x0, y0, x1, y1, t, pen) {
    if (t <= 0) return;
    const cx = x0 + (x1 - x0) * t;
    const cy = y0 + (y1 - y0) * t;
    ctx.beginPath();
    ctx.moveTo(x0, y0);
    ctx.lineTo(cx, cy);
    ctx.stroke();
    if (t < 1 && pen) pen.x = cx, pen.y = cy;
  },

  _partialArc(ctx, x, y, r, start, end, t, pen) {
    if (t <= 0) return;
    const cur = start + (end - start) * t;
    ctx.beginPath();
    ctx.arc(x, y, r, start, cur);
    ctx.stroke();
    if (t < 1 && pen) {
      pen.x = x + Math.cos(cur) * r;
      pen.y = y + Math.sin(cur) * r;
    }
  },

  _captionsFor(scene) {
    const map = {
      materials: [
        [0.0, "1️⃣ முதலில் A4 Notebook / Sketch Paper எடுத்துக்கோங்க!"],
        [0.25, "2️⃣ Pencil (HB & 2B) எடுத்து, மெதுவா பிடிச்சுக்கோங்க!"],
        [0.52, "3️⃣ Eraser + Sharpener பக்கத்துல வச்சுக்கோங்க!"],
        [0.78, "4️⃣ சூப்பர்! இப்போ நீங்க வரையத் தயார்! 🎉"],
      ],
      line: [
        [0.0, "1️⃣ கையை இறுக்காம ஃப்ரீயா வச்சு நேர்கோடு இழுங்க!"],
        [0.28, "2️⃣ மெல்லிசா ஆரம்பிச்சு, கொஞ்சம் அழுத்தி வரையுங்க!"],
        [0.55, "3️⃣ இப்போ அலை மாதிரி வளைவுக் கோடு (Curve) போடுங்க!"],
        [0.78, "4️⃣ முட்டை வடிவம் (Ellipse) & சாய்வு கோடுகள் (Hatching)!"],
      ],
      sphere: [
        [0.0, "1️⃣ முதலில் மெல்லிசா ஒரு வட்டம் (Circle) போடுங்க!"],
        [0.22, "2️⃣ மேல இடது பக்கம் சூரியன்/ஒளி (Light) வருது!"],
        [0.42, "3️⃣ வலது கீழ் பக்கம் மெதுவா நிழல் (Shadow) போடுங்க!"],
        [0.65, "4️⃣ நடுவுல அடர் நிழல் (Core Shadow) + கீழே நிழல்!"],
        [0.84, "5️⃣ வெள்ளைப் புள்ளி (Highlight) விட்டா 3D பந்து ரெடி! ✨"],
      ],
      loomis: [
        [0.0, "1️⃣ ஒரு பந்து மாதிரி வட்டம் (Head Ball) போடுங்க!"],
        [0.22, "2️⃣ நடுவுல நேர் கோடும், புருவக் கோடும் போடுங்க!"],
        [0.45, "3️⃣ பக்கவாட்டுல சிறிதா வெட்டி (Side Slice) நாடி இழுங்க!"],
        [0.68, "4️⃣ கண், மூக்கு, வாய் சமமான இடத்துல வைங்க!"],
        [0.86, "5️⃣ சூப்பர்! ஈஸியா முகம் (Face) வந்தாச்சு! 😊"],
      ],
      eye: [
        [0.0, "1️⃣ முதல்ல சின்ன பந்து (Eyeball) மாதிரி வட்டம் போடுங்க!"],
        [0.24, "2️⃣ பாதாம் (Almond) வடிவத்துல இமை வரைங்க!"],
        [0.48, "3️⃣ நடுவுல கருவிழி (Iris) + சின்ன கருப்பு வட்டம் (Pupil)!"],
        [0.72, "4️⃣ ✨ ஒரு வெள்ளைப் புள்ளி (Catchlight) வச்சா கண் உயிர்ப்பாகும்!"],
        [0.88, "5️⃣ மேல அடர் புருவம் & இமை முடி! செம்ம! 👀"],
      ],
      perspective: [
        [0.0, "1️⃣ நடுவுல ஒரு நேர்கோடு (Horizon / Eye Line) போடுங்க!"],
        [0.22, "2️⃣ இடது & வலது முனையில் 2 புள்ளி (VP1, VP2) வைங்க!"],
        [0.45, "3️⃣ புள்ளியில இருந்து கட்டிடத்துக் கோடுகள் இழுங்க!"],
        [0.72, "4️⃣ ஒரு பக்கம் நிழல் போடுங்க — 3D பெட்டி ரெடி! 🏠"],
      ],
      forms: [
        [0.0, "1️⃣ சாதாரண சதுரம், வட்டம், முக்கோணம் (Flat Shapes)!"],
        [0.32, "2️⃣ பக்கவாட்டுக் கோடு இழுத்தா 3D பெட்டி (Cube)!"],
        [0.62, "3️⃣ ரெண்டு வட்டம் சேர்த்தா சிலிண்டர் (Cylinder)!"],
        [0.82, "4️⃣ உலகத்துல எல்லாமே இந்த 4 வடிவம் தான்! ✨"],
      ],
      gesture: [
        [0.0, "1️⃣ முதல்ல ஒரு நெளிந்த S-கோடு (Line of Action)!"],
        [0.28, "2️⃣ மேல முட்டை மாதிரி தலை (Head Oval)!"],
        [0.54, "3️⃣ மார்பு & இடுப்புப் பெட்டி (Ribcage & Hip Box)!"],
        [0.78, "4️⃣ கை, கால் கோடுகள் சேர்த்தா நடக்கும் உருவம் ரெடி! 🏃"],
      ],
      watercolor: [
        [0.0, "1️⃣ முதலில் தண்ணீர் தடவுங்க (Wet Paper)!"],
        [0.3, "2️⃣ மேலிருந்து கீழே மெதுவா வண்ணம் பரப்புங்க (Wash)!"],
        [0.6, "3️⃣ ஈரத்துல ஈரம் கலக்குங்க — மிருதுவான வானம்!"],
        [0.82, "4️⃣ காய்ஞ்சதும் அடர் மலை வரைஞ்சா ஓவியம் ரெடி! 🎨"],
      ],
      color: [
        [0.0, "1️⃣ 3 மந்திர வண்ணங்கள்: சிவப்பு, மஞ்சள், நீலம்!"],
        [0.35, "2️⃣ சிவப்பு + மஞ்சள் = ஆரஞ்சு (Orange)!"],
        [0.62, "3️⃣ நீலம் + மஞ்சள் = பச்சை (Green)!"],
        [0.82, "4️⃣ சிவப்பு + நீலம் = ஊதா (Purple)! வண்ணச் சக்கரம் ரெடி! 🌈"],
      ],
      mandala: [
        [0.0, "1️⃣ நடுப்புள்ளியில இருந்து 3 வட்டம் (Rings) போடுங்க!"],
        [0.3, "2️⃣ சமமா கோடுகள் பிரிங்க (Equal Guides)!"],
        [0.58, "3️⃣ ஒவ்வொரு இடத்திலயும் இதே இதழ் (Petal) வரையுங்க!"],
        [0.82, "4️⃣ சுற்றிலும் புள்ளிகள் வச்சா அழகான மண்டலா ரெடி! 🌸"],
      ],
      composition: [
        [0.0, "1️⃣ கட்டத்தைப் போட்டு # மாதிரி 4 கோடு (Rule of Thirds)!"],
        [0.3, "2️⃣ அந்தப் புள்ளியில முக்கிய பொருளை வைங்க!"],
        [0.62, "3️⃣ தூரத்து மலை + பக்கத்துல மரம் வரையுங்க!"],
        [0.84, "4️⃣ பார்வையை இழுக்கும் அழகான காட்சி ரெடி! 🖼️"],
      ],
      layers: [
        [0.0, "1️⃣ Layer 1: மெல்லிய பென்சில் கோடு (Sketch)!"],
        [0.3, "2️⃣ Layer 2: அடிப்படை வண்ணம் (Base Colour)!"],
        [0.6, "3️⃣ Layer 3: நிழல் (Shadow Layer)!"],
        [0.82, "4️⃣ Layer 4: பளபளக்கும் ஒளி (Highlight)! டிஜிட்டல் ரெடி! 💻"],
      ],
      sculpture: [
        [0.0, "1️⃣ முதலில் கம்பி எலும்புக்கூடு (Armature)!"],
        [0.35, "2️⃣ பெரிய களிமண் உருண்டைகளை வைங்க (Big Mass)!"],
        [0.68, "3️⃣ மெதுவா தேய்ச்சு வடிவம் கொடுங்க (Smooth Form)!"],
        [0.85, "4️⃣ சுற்றிப் பாருங்க — 360° சிலை ரெடி! 🗿"],
      ],
      wrong_vs_right: [
        [0.0, "👀 இடது & வலது பக்கத்தைக் கவனமாப் பாருங்க!"],
        [0.32, "❌ இடது (Wrong): அழுத்தமா, கோணலா, நிழல் இல்லாம இருக்கு!"],
        [0.64, "✅ வலது (Right): மெதுவா, வட்டமா, அழகான நிழலோட இருக்கு!"],
        [0.86, "💡 நீங்களும் வலது பக்கம் மாதிரி மெதுவா ட்ரை பண்ணுங்க!"],
      ],
      finish_polish: [
        [0.0, "1️⃣ படத்தைக் கொஞ்சம் தூரம் வச்சுப் பாருங்க!"],
        [0.3, "2️⃣ இருண்ட இடங்களை (Shadows) இன்னும் கொஞ்சம் அடர் ஆக்குங்க!"],
        [0.62, "3️⃣ ✨ ஒளிப் புள்ளி (Highlight) & உங்கள் கையொப்பம் (Sign)!"],
        [0.84, "4️⃣ சூப்பர் ஸ்டார்! இப்போ போட்டோ எடுத்து Submit பண்ணுங்க! 🌟"],
      ],
    };
    return map[scene] || map.sphere;
  },

  _renderSceneFrame(ctx, W, H, scene, p) {
    AV.motion._drawPaper(ctx, W, H);
    const pen = { x: -100, y: -100 };
    const seg = AV.motion._seg;
    ctx.lineCap = "round";
    ctx.lineJoin = "round";

    if (scene === "materials") {
      // Paper sheet
      const t1 = seg(p, 0.0, 0.25);
      ctx.save();
      ctx.globalAlpha = t1;
      ctx.fillStyle = "#fff";
      ctx.strokeStyle = "#181818";
      ctx.lineWidth = 2;
      ctx.fillRect(100, 72, 190, 210);
      ctx.strokeRect(100, 72, 190, 210);
      ctx.fillStyle = "#333";
      ctx.font = "bold 14px sans-serif";
      ctx.fillText("1. Paper", 160, 180);
      ctx.restore();

      // Pencil
      const t2 = seg(p, 0.25, 0.52);
      if (t2 > 0) {
        const px = 340 + (1 - t2) * 80;
        ctx.save(); ctx.globalAlpha = t2;
        ctx.fillStyle = "#1c1c1c"; ctx.fillRect(px, 118, 175, 16);
        ctx.fillStyle = "#e8c89e";
        ctx.beginPath(); ctx.moveTo(px, 118); ctx.lineTo(px - 28, 126); ctx.lineTo(px, 134); ctx.closePath(); ctx.fill();
        ctx.fillStyle = "#cf8c82"; ctx.fillRect(px + 175, 118, 16, 16);
        ctx.fillStyle = "#222"; ctx.font = "bold 14px sans-serif";
        ctx.fillText("2. Pencil (HB / 2B)", 350, 162);
        ctx.restore();
        pen.x = px - 28; pen.y = 126;
      }

      // Eraser + sharpener
      const t3 = seg(p, 0.52, 0.78);
      if (t3 > 0) {
        ctx.save(); ctx.globalAlpha = t3;
        ctx.fillStyle = "#f2efe8"; ctx.strokeStyle = "#181818"; ctx.lineWidth = 2;
        ctx.fillRect(350, 200, 68, 36); ctx.strokeRect(350, 200, 68, 36);
        ctx.fillStyle = "#2a2a2a"; ctx.fillRect(442, 202, 40, 32);
        ctx.beginPath(); ctx.arc(462, 218, 8, 0, Math.PI * 2); ctx.fillStyle = "#ccc"; ctx.fill();
        ctx.fillStyle = "#222"; ctx.font = "bold 14px sans-serif";
        ctx.fillText("3. Eraser & Sharpener", 350, 260);
        ctx.restore();
      }

      // Big checkmark
      const t4 = seg(p, 0.78, 1.0);
      if (t4 > 0) {
        ctx.save(); ctx.strokeStyle = "#1f6e3d"; ctx.lineWidth = 6;
        AV.motion._partialLine(ctx, 560, 175, 588, 204, seg(t4, 0, 0.45), pen);
        AV.motion._partialLine(ctx, 588, 204, 636, 146, seg(t4, 0.45, 1), pen);
        ctx.fillStyle = "#1f6e3d"; ctx.font = "bold 18px sans-serif";
        ctx.fillText("READY!", 564, 240);
        ctx.restore();
      }
    } else if (scene === "line") {
      ctx.strokeStyle = "#181818";
      ctx.lineWidth = 2.5;
      AV.motion._partialLine(ctx, 70, 92, 370, 92, seg(p, 0.0, 0.25), pen);
      ctx.lineWidth = 1.2;
      AV.motion._partialLine(ctx, 70, 126, 370, 126, seg(p, 0.14, 0.36), pen);
      ctx.lineWidth = 4.2;
      AV.motion._partialLine(ctx, 70, 160, 370, 160, seg(p, 0.28, 0.52), pen);
      // Wave curve
      const tw = seg(p, 0.5, 0.75);
      if (tw > 0) {
        ctx.lineWidth = 2.4; ctx.beginPath();
        const maxX = 70 + 300 * tw;
        for (let x = 70; x <= maxX; x += 4) {
          const y = 228 + Math.sin((x - 70) / 28) * 28;
          if (x === 70) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          pen.x = x; pen.y = y;
        }
        ctx.stroke();
      }
      // Ellipse
      const te = seg(p, 0.72, 0.9);
      if (te > 0) {
        ctx.lineWidth = 2; ctx.beginPath();
        ctx.ellipse(540, 130, 92, 42, 0, 0, Math.PI * 2 * te);
        ctx.stroke();
        pen.x = 540 + Math.cos(Math.PI * 2 * te) * 92;
        pen.y = 130 + Math.sin(Math.PI * 2 * te) * 42;
      }
      // Hatching
      const th = seg(p, 0.84, 1.0);
      if (th > 0) {
        const cnt = Math.floor(th * 9);
        ctx.lineWidth = 1.6;
        for (let i = 0; i < cnt; i++) {
          ctx.beginPath(); ctx.moveTo(455 + i * 18, 258); ctx.lineTo(485 + i * 18, 200); ctx.stroke();
        }
      }
    } else if (scene === "sphere") {
      // Circle
      ctx.strokeStyle = "#181818"; ctx.lineWidth = 2.4;
      AV.motion._partialArc(ctx, 320, 182, 92, -Math.PI / 2, Math.PI * 1.5, seg(p, 0.0, 0.24), pen);
      // Light sun + rays
      const tl = seg(p, 0.2, 0.42);
      if (tl > 0) {
        ctx.save(); ctx.globalAlpha = tl;
        ctx.fillStyle = "#e8a829";
        ctx.beginPath(); ctx.arc(125, 78, 22, 0, Math.PI * 2); ctx.fill();
        ctx.strokeStyle = "#d99214"; ctx.lineWidth = 2;
        AV.motion._partialLine(ctx, 152, 92, 224, 132, tl, pen);
        ctx.fillStyle = "#111"; ctx.font = "bold 12px sans-serif";
        ctx.fillText("LIGHT ☀️", 94, 118);
        ctx.restore();
      }
      // Midtone + Core shadow
      const ts = seg(p, 0.38, 0.72);
      if (ts > 0) {
        ctx.save();
        ctx.beginPath(); ctx.arc(320, 182, 91, 0, Math.PI * 2); ctx.clip();
        ctx.globalAlpha = ts * 0.92;
        const g = ctx.createRadialGradient(284, 146, 12, 320, 182, 110);
        g.addColorStop(0, "#ffffff"); g.addColorStop(0.35, "#e0e0e0");
        g.addColorStop(0.68, "#474747"); g.addColorStop(0.86, "#1f1f1f"); g.addColorStop(1, "#6c6c6c");
        ctx.fillStyle = g; ctx.fillRect(225, 86, 192, 192);
        ctx.restore();
      }
      // Cast shadow
      const tc = seg(p, 0.62, 0.85);
      if (tc > 0) {
        ctx.save(); ctx.globalAlpha = tc * 0.38;
        ctx.fillStyle = "#111";
        ctx.beginPath(); ctx.ellipse(435, 266, 98 * tc, 20, 0, 0, Math.PI * 2); ctx.fill();
        ctx.restore();
      }
      // Highlight sparkle + labels
      const th = seg(p, 0.82, 1.0);
      if (th > 0) {
        ctx.save(); ctx.globalAlpha = th;
        ctx.fillStyle = "#fff";
        ctx.beginPath(); ctx.arc(282, 142, 11, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = "#111"; ctx.font = "bold 12px sans-serif";
        ctx.fillText("Highlight ✨", 475, 110);
        ctx.fillText("Core Shadow", 475, 165);
        ctx.fillText("Cast Shadow", 475, 220);
        ctx.restore();
      }
    } else if (scene === "loomis") {
      ctx.strokeStyle = "#181818"; ctx.lineWidth = 2.2;
      AV.motion._partialArc(ctx, 350, 152, 74, -Math.PI / 2, Math.PI * 1.5, seg(p, 0.0, 0.24), pen);
      ctx.strokeStyle = "#888"; ctx.lineWidth = 1.3; ctx.setLineDash([5, 4]);
      AV.motion._partialLine(ctx, 350, 66, 350, 272, seg(p, 0.22, 0.38), pen);
      AV.motion._partialLine(ctx, 264, 152, 436, 152, seg(p, 0.32, 0.46), pen);
      ctx.setLineDash([]);
      // Side slice + jaw
      ctx.strokeStyle = "#181818"; ctx.lineWidth = 2.2;
      const tj = seg(p, 0.46, 0.68);
      if (tj > 0) {
        ctx.beginPath(); ctx.ellipse(406, 152, 18, 46, 0, 0, Math.PI * 2 * tj); ctx.stroke();
        AV.motion._partialLine(ctx, 278, 172, 314, 246, seg(tj, 0, 0.5), pen);
        AV.motion._partialLine(ctx, 314, 246, 350, 266, seg(tj, 0.4, 0.8), pen);
        AV.motion._partialLine(ctx, 350, 266, 396, 232, seg(tj, 0.7, 1), pen);
      }
      // Eyes, nose, mouth
      const tf = seg(p, 0.68, 0.92);
      if (tf > 0) {
        ctx.save(); ctx.globalAlpha = tf;
        ctx.lineWidth = 2;
        ctx.beginPath(); ctx.ellipse(322, 168, 14, 6, 0, 0, Math.PI * 2); ctx.stroke();
        ctx.beginPath(); ctx.ellipse(374, 168, 14, 6, 0, 0, Math.PI * 2); ctx.stroke();
        ctx.beginPath(); ctx.arc(322, 168, 3, 0, Math.PI * 2); ctx.arc(374, 168, 3, 0, Math.PI * 2); ctx.fillStyle = "#111"; ctx.fill();
        ctx.beginPath(); ctx.moveTo(350, 164); ctx.lineTo(344, 198); ctx.lineTo(358, 198); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(328, 224); ctx.quadraticCurveTo(350, 238, 372, 224); ctx.stroke();
        ctx.restore();
      }
    } else if (scene === "eye") {
      ctx.strokeStyle = "#b0aca2"; ctx.lineWidth = 1.5; ctx.setLineDash([4, 4]);
      AV.motion._partialArc(ctx, 350, 178, 86, 0, Math.PI * 2, seg(p, 0.0, 0.22), pen);
      ctx.setLineDash([]);
      // Almond eyelids
      ctx.strokeStyle = "#181818"; ctx.lineWidth = 3;
      const te = seg(p, 0.2, 0.48);
      if (te > 0) {
        ctx.beginPath(); ctx.moveTo(222, 182); ctx.quadraticCurveTo(348, 92, 476, 178); ctx.stroke();
        if (te > 0.45) {
          ctx.lineWidth = 2;
          ctx.beginPath(); ctx.moveTo(222, 182); ctx.quadraticCurveTo(348, 260, 476, 178); ctx.stroke();
        }
        pen.x = 222 + 254 * te; pen.y = 148;
      }
      // Iris & Pupil
      const ti = seg(p, 0.45, 0.72);
      if (ti > 0) {
        ctx.save(); ctx.globalAlpha = ti;
        ctx.fillStyle = "#4d4d4d"; ctx.beginPath(); ctx.arc(350, 172, 44, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = "#0e0e0e"; ctx.beginPath(); ctx.arc(350, 172, 18, 0, Math.PI * 2); ctx.fill();
        ctx.restore();
      }
      // Catchlight sparkle
      const tc = seg(p, 0.68, 0.86);
      if (tc > 0) {
        ctx.fillStyle = "#fff";
        ctx.beginPath(); ctx.arc(332, 152, 10 * tc, 0, Math.PI * 2); ctx.fill();
        ctx.beginPath(); ctx.arc(366, 188, 4 * tc, 0, Math.PI * 2); ctx.fill();
      }
      // Eyebrow
      const tb = seg(p, 0.82, 1.0);
      if (tb > 0) {
        ctx.strokeStyle = "#181818"; ctx.lineWidth = 6;
        AV.motion._partialLine(ctx, 214, 104, 344, 78, seg(tb, 0, 0.55), pen);
        AV.motion._partialLine(ctx, 344, 78, 488, 108, seg(tb, 0.5, 1), pen);
      }
    } else if (scene === "perspective") {
      ctx.strokeStyle = "#888"; ctx.lineWidth = 1.6; ctx.setLineDash([7, 5]);
      AV.motion._partialLine(ctx, 36, 168, 664, 168, seg(p, 0.0, 0.22), pen);
      ctx.setLineDash([]);
      if (p > 0.18) {
        ctx.fillStyle = "#111";
        ctx.beginPath(); ctx.arc(70, 168, 6, 0, Math.PI * 2); ctx.fill();
        ctx.beginPath(); ctx.arc(630, 168, 6, 0, Math.PI * 2); ctx.fill();
        ctx.font = "bold 11px sans-serif";
        ctx.fillText("VP1", 58, 190); ctx.fillText("VP2", 618, 190);
      }
      ctx.strokeStyle = "#bdbdbd"; ctx.lineWidth = 1.1;
      const tr = seg(p, 0.25, 0.5);
      AV.motion._partialLine(ctx, 70, 168, 350, 74, tr, pen);
      AV.motion._partialLine(ctx, 70, 168, 350, 266, tr, pen);
      AV.motion._partialLine(ctx, 630, 168, 350, 74, tr, pen);
      AV.motion._partialLine(ctx, 630, 168, 350, 266, tr, pen);
      const tb = seg(p, 0.5, 1.0);
      if (tb > 0) {
        ctx.save(); ctx.globalAlpha = tb;
        ctx.fillStyle = "#e8e4db"; ctx.strokeStyle = "#181818"; ctx.lineWidth = 2.4;
        ctx.beginPath(); ctx.moveTo(350, 74); ctx.lineTo(240, 111); ctx.lineTo(240, 228); ctx.lineTo(350, 266); ctx.closePath(); ctx.fill(); ctx.stroke();
        ctx.fillStyle = "#5c5c5c";
        ctx.beginPath(); ctx.moveTo(350, 74); ctx.lineTo(460, 111); ctx.lineTo(460, 228); ctx.lineTo(350, 266); ctx.closePath(); ctx.fill(); ctx.stroke();
        ctx.restore();
      }
    } else if (scene === "watercolor") {
      const tw = seg(p, 0.0, 0.45);
      if (tw > 0) {
        const g = ctx.createLinearGradient(0, 30, 0, 260);
        g.addColorStop(0, `rgba(60,115,175,${0.55 * tw})`);
        g.addColorStop(0.6, `rgba(170,205,230,${0.45 * tw})`);
        g.addColorStop(1, "rgba(255,255,255,0.05)");
        ctx.fillStyle = g;
        ctx.fillRect(60, 36, 580 * tw, 240);
        pen.x = 60 + 580 * tw; pen.y = 90;
      }
      const tb = seg(p, 0.35, 0.72);
      if (tb > 0) {
        ctx.save(); ctx.globalAlpha = tb * 0.45;
        ctx.fillStyle = "#5a86ad";
        ctx.beginPath(); ctx.arc(210, 120, 62, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = "#7a9e6c";
        ctx.beginPath(); ctx.arc(460, 165, 52, 0, Math.PI * 2); ctx.fill();
        ctx.restore();
      }
      const tm = seg(p, 0.68, 1.0);
      if (tm > 0) {
        ctx.save(); ctx.globalAlpha = tm * 0.78;
        ctx.fillStyle = "#2b4254";
        ctx.beginPath(); ctx.moveTo(60, 276); ctx.lineTo(205, 162); ctx.lineTo(340, 232); ctx.lineTo(485, 146); ctx.lineTo(640, 276); ctx.closePath(); ctx.fill();
        ctx.restore();
      }
    } else if (scene === "color") {
      const pairs = [
        [150, 150, "#d93b30", "RED", 0.0],
        [270, 150, "#f2c12e", "YELLOW", 0.12],
        [390, 150, "#ea7a23", "ORANGE", 0.34],
        [150, 242, "#2f6bc4", "BLUE", 0.48],
        [270, 242, "#f2c12e", "YELLOW", 0.56],
        [390, 242, "#3c9a5f", "GREEN", 0.74],
      ];
      pairs.forEach(([x, y, col, label, start]) => {
        const t = seg(p, start, start + 0.18);
        if (t > 0) {
          ctx.save(); ctx.globalAlpha = t;
          ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y, 30 * t, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = "#111"; ctx.font = "bold 11px sans-serif"; ctx.textAlign = "center";
          ctx.fillText(label, x, y + 46);
          ctx.restore();
        }
      });
      ctx.fillStyle = "#111"; ctx.font = "bold 22px sans-serif"; ctx.textAlign = "center";
      if (p > 0.25) { ctx.fillText("+", 210, 158); ctx.fillText("=", 330, 158); }
      if (p > 0.65) { ctx.fillText("+", 210, 250); ctx.fillText("=", 330, 250); }
      if (p > 0.8) {
        ctx.fillStyle = "#7c47a3"; ctx.beginPath(); ctx.arc(545, 195, 42, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = "#111"; ctx.font = "bold 12px sans-serif"; ctx.fillText("RED+BLUE=PURPLE", 545, 258);
      }
      ctx.textAlign = "left";
    } else if (scene === "mandala") {
      const cx = 350, cy = 166;
      ctx.strokeStyle = "#181818"; ctx.lineWidth = 1.6;
      [26, 58, 92, 118].forEach((r, idx) => {
        AV.motion._partialArc(ctx, cx, cy, r, 0, Math.PI * 2, seg(p, idx * 0.08, idx * 0.08 + 0.22), pen);
      });
      const petals = Math.floor(seg(p, 0.34, 0.92) * 12);
      for (let i = 0; i < petals; i++) {
        const a = (Math.PI * 2 * i) / 12;
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(a);
        ctx.beginPath(); ctx.moveTo(0, -28); ctx.quadraticCurveTo(22, -62, 0, -90); ctx.quadraticCurveTo(-22, -62, 0, -28);
        ctx.fillStyle = i % 2 === 0 ? "#242424" : "#d8d4ca"; ctx.fill(); ctx.stroke();
        ctx.beginPath(); ctx.arc(0, -104, 5, 0, Math.PI * 2); ctx.fillStyle = "#111"; ctx.fill();
        ctx.restore();
        pen.x = cx + Math.sin(a) * 90; pen.y = cy - Math.cos(a) * 90;
      }
    } else if (scene === "gesture") {
      ctx.strokeStyle = "#9e9e9e"; ctx.lineWidth = 2.5; ctx.setLineDash([6, 4]);
      const t1 = seg(p, 0.0, 0.28);
      if (t1 > 0) {
        ctx.beginPath(); ctx.moveTo(350, 56); ctx.bezierCurveTo(395, 115, 310, 175, 358, 255); ctx.stroke();
      }
      ctx.setLineDash([]);
      ctx.strokeStyle = "#181818"; ctx.lineWidth = 2.5;
      if (p > 0.24) {
        ctx.beginPath(); ctx.ellipse(354, 72, 18, 24, 0, 0, Math.PI * 2 * seg(p, 0.24, 0.45)); ctx.stroke();
      }
      if (p > 0.45) {
        ctx.strokeRect(326, 108, 52, 46);
        ctx.strokeRect(330, 166, 44, 24);
      }
      const tl = seg(p, 0.65, 1.0);
      if (tl > 0) {
        AV.motion._partialLine(ctx, 326, 112, 278, 174, tl, pen);
        AV.motion._partialLine(ctx, 378, 112, 428, 146, tl, pen);
        AV.motion._partialLine(ctx, 338, 190, 312, 272, tl, pen);
        AV.motion._partialLine(ctx, 368, 190, 398, 272, tl, pen);
      }
    } else if (scene === "forms") {
      ctx.strokeStyle = "#181818"; ctx.lineWidth = 2.2;
      const t1 = seg(p, 0.0, 0.3);
      if (t1 > 0) { ctx.strokeRect(90, 118, 90, 90); ctx.fillStyle = "#111"; ctx.font = "bold 12px sans-serif"; ctx.fillText("Flat Square", 98, 232); }
      const t2 = seg(p, 0.3, 0.62);
      if (t2 > 0) {
        ctx.save(); ctx.globalAlpha = t2;
        ctx.fillStyle = "#ebe7de"; ctx.fillRect(256, 128, 92, 92); ctx.strokeRect(256, 128, 92, 92);
        ctx.fillStyle = "#cfcbc2"; ctx.beginPath(); ctx.moveTo(256, 128); ctx.lineTo(294, 98); ctx.lineTo(386, 98); ctx.lineTo(348, 128); ctx.closePath(); ctx.fill(); ctx.stroke();
        ctx.fillStyle = "#5c5c5c"; ctx.beginPath(); ctx.moveTo(348, 128); ctx.lineTo(386, 98); ctx.lineTo(386, 190); ctx.lineTo(348, 220); ctx.closePath(); ctx.fill(); ctx.stroke();
        ctx.fillStyle = "#111"; ctx.fillText("3D Cube", 282, 246);
        ctx.restore();
      }
      const t3 = seg(p, 0.6, 1.0);
      if (t3 > 0) {
        ctx.save(); ctx.globalAlpha = t3;
        ctx.fillStyle = "#dcd9d2"; ctx.fillRect(468, 108, 96, 118); ctx.strokeRect(468, 108, 96, 118);
        ctx.fillStyle = "#f4f2ec"; ctx.beginPath(); ctx.ellipse(516, 108, 48, 16, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
        ctx.fillStyle = "#111"; ctx.fillText("3D Cylinder", 482, 250);
        ctx.restore();
      }
    } else if (scene === "layers") {
      const names = ["Layer 1: Sketch", "Layer 2: Colours", "Layer 3: Shadows", "Layer 4: Highlights"];
      const cols = ["#faf8f2", "#d9c2a3", "#737373", "#ffffff"];
      names.forEach((n, i) => {
        const t = seg(p, i * 0.22, i * 0.22 + 0.28);
        if (t > 0) {
          const y = 230 - i * 44 + (1 - t) * 28;
          ctx.save(); ctx.globalAlpha = t * 0.92;
          ctx.fillStyle = cols[i]; ctx.strokeStyle = "#181818"; ctx.lineWidth = 2;
          ctx.beginPath(); ctx.moveTo(150, y); ctx.lineTo(290, y - 34); ctx.lineTo(430, y); ctx.lineTo(290, y + 34); ctx.closePath(); ctx.fill(); ctx.stroke();
          ctx.fillStyle = "#111"; ctx.font = "bold 13px sans-serif";
          ctx.fillText(n, 456, y + 5);
          ctx.restore();
        }
      });
    } else if (scene === "sculpture") {
      ctx.fillStyle = "#222"; ctx.fillRect(260, 244, 180, 24);
      const t1 = seg(p, 0.0, 0.35);
      if (t1 > 0) {
        ctx.strokeStyle = "#444"; ctx.lineWidth = 4;
        AV.motion._partialLine(ctx, 350, 244, 350, 96, t1, pen);
      }
      const t2 = seg(p, 0.35, 1.0);
      if (t2 > 0) {
        ctx.save(); ctx.globalAlpha = t2;
        const g = ctx.createLinearGradient(290, 0, 410, 0);
        g.addColorStop(0, "#d8d4ca"); g.addColorStop(0.35, "#f5f2eb"); g.addColorStop(0.75, "#4a4a4a"); g.addColorStop(1, "#7a7a7a");
        ctx.fillStyle = g; ctx.strokeStyle = "#181818"; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(324, 244); ctx.bezierCurveTo(286, 178, 304, 108, 350, 74); ctx.bezierCurveTo(396, 108, 414, 178, 376, 244); ctx.closePath(); ctx.fill(); ctx.stroke();
        ctx.restore();
      }
    } else if (scene === "composition") {
      ctx.strokeStyle = "#181818"; ctx.lineWidth = 2;
      ctx.strokeRect(110, 52, 480, 224);
      const tg = seg(p, 0.0, 0.3);
      if (tg > 0) {
        ctx.strokeStyle = "#888"; ctx.setLineDash([6, 4]);
        AV.motion._partialLine(ctx, 270, 52, 270, 276, tg, pen);
        AV.motion._partialLine(ctx, 430, 52, 430, 276, tg, pen);
        AV.motion._partialLine(ctx, 110, 127, 590, 127, tg, pen);
        AV.motion._partialLine(ctx, 110, 201, 590, 201, tg, pen);
        ctx.setLineDash([]);
      }
      if (p > 0.3) {
        ctx.fillStyle = "#c94635"; ctx.beginPath(); ctx.arc(270, 127, 16 * seg(p, 0.3, 0.55), 0, Math.PI * 2); ctx.fill();
      }
      if (p > 0.55) {
        ctx.fillStyle = "#d4d0c5"; ctx.beginPath(); ctx.moveTo(110, 276); ctx.lineTo(240, 174); ctx.lineTo(380, 228); ctx.lineTo(520, 152); ctx.lineTo(590, 276); ctx.closePath(); ctx.fill();
        ctx.fillStyle = "#1a1a1a"; ctx.fillRect(256, 138, 28, 138);
      }
    } else if (scene === "wrong_vs_right") {
      // Divider
      ctx.strokeStyle = "#c7c3ba"; ctx.lineWidth = 2; ctx.setLineDash([6, 6]);
      ctx.beginPath(); ctx.moveTo(350, 28); ctx.lineTo(350, 286); ctx.stroke();
      ctx.setLineDash([]);
      // Left: WRONG
      ctx.fillStyle = "#a32222"; ctx.font = "bold 16px sans-serif";
      ctx.fillText("❌ WRONG (தவறு)", 100, 56);
      const tw = seg(p, 0.1, 0.5);
      if (tw > 0) {
        ctx.strokeStyle = "#111"; ctx.lineWidth = 5.5;
        ctx.beginPath();
        for (let i = 0; i <= 20 * tw; i++) {
          const a = (i / 20) * Math.PI * 2;
          const jitter = Math.sin(i * 3.7) * 9;
          const x = 180 + Math.cos(a) * (62 + jitter);
          const y = 170 + Math.sin(a) * (62 - jitter * 0.7);
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
        ctx.fillStyle = "#7a1b1b"; ctx.font = "12px sans-serif";
        ctx.fillText("Over-pressed, shaky, flat!", 106, 266);
      }
      // Right: RIGHT
      ctx.fillStyle = "#1f6e3d"; ctx.font = "bold 16px sans-serif";
      ctx.fillText("✅ RIGHT (சரி)", 458, 56);
      const tr = seg(p, 0.45, 0.95);
      if (tr > 0) {
        ctx.strokeStyle = "#181818"; ctx.lineWidth = 2;
        AV.motion._partialArc(ctx, 520, 170, 62, 0, Math.PI * 2, seg(tr, 0, 0.55), pen);
        const s2 = seg(tr, 0.45, 1.0);
        if (s2 > 0) {
          ctx.save(); ctx.beginPath(); ctx.arc(520, 170, 61, 0, Math.PI * 2); ctx.clip();
          const g = ctx.createRadialGradient(498, 148, 8, 520, 170, 74);
          g.addColorStop(0, "#fff"); g.addColorStop(0.5, "#d8d8d8"); g.addColorStop(0.85, "#333"); g.addColorStop(1, "#707070");
          ctx.globalAlpha = s2; ctx.fillStyle = g; ctx.fillRect(450, 100, 140, 140); ctx.restore();
        }
        ctx.fillStyle = "#1f6e3d"; ctx.font = "12px sans-serif";
        ctx.fillText("Light, smooth, 3D shadow!", 448, 266);
      }
    } else if (scene === "finish_polish") {
      ctx.strokeStyle = "#181818"; ctx.lineWidth = 2;
      ctx.fillStyle = "#ffffff"; ctx.fillRect(210, 56, 280, 210); ctx.strokeRect(210, 56, 280, 210);
      // Finished sphere inside frame
      const g = ctx.createRadialGradient(326, 134, 10, 350, 160, 78);
      g.addColorStop(0, "#fff"); g.addColorStop(0.45, "#dcdcdc"); g.addColorStop(0.82, "#242424"); g.addColorStop(1, "#6b6b6b");
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(350, 160, 68, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "rgba(0,0,0,0.3)"; ctx.beginPath(); ctx.ellipse(404, 224, 62, 12, 0, 0, Math.PI * 2); ctx.fill();
      const ts = seg(p, 0.4, 1.0);
      if (ts > 0) {
        ctx.save(); ctx.globalAlpha = ts;
        ctx.fillStyle = "#d99b1e"; ctx.font = "bold 24px sans-serif";
        ctx.fillText("⭐", 162, 118); ctx.fillText("✨", 514, 116); ctx.fillText("🌟", 514, 224);
        ctx.fillStyle = "#111"; ctx.font = "italic 16px Georgia, serif";
        ctx.fillText("Your Name ✓", 388, 254);
        ctx.restore();
      }
    }

    if (pen.x > 0 && pen.y > 0 && p < 0.99) {
      AV.motion._drawPencil(ctx, pen.x, pen.y);
    }
  },

  mount(containerId, opts = {}) {
    AV.motion.stop();
    const host = document.getElementById(containerId);
    if (!host) return;
    const scene = AV.motion._pickScene(opts.plateKey, opts.stepOrder, opts.lessonTitle);
    const captions = AV.motion._captionsFor(scene);
    const durationMs = 11000;
    let playing = true;
    let speed = 1.0;
    let progress = 0;
    let lastTs = performance.now();

    host.innerHTML = `
      <div class="motion-player-box">
        <div class="flex justify-between items-center wrap gap-2" style="padding:10px 14px;background:#141414;color:#f5f3ee;">
          <div class="flex items-center gap-2">
            <span class="badge" style="background:#f5f3ee;color:#111;">🎬 MOTION VIDEO</span>
            <span class="small" style="font-weight:600;">${AV.esc(opts.stepTitle || "Animated Step Demo")}</span>
          </div>
          <button class="btn btn-sm" id="mp-listen-btn" style="background:rgba(255,255,255,0.14);color:#fff;border-color:rgba(255,255,255,0.3);">🔊 கேளுங்க (Listen)</button>
        </div>
        <div class="motion-canvas-stage">
          <canvas id="mp-canvas" width="700" height="310"></canvas>
        </div>
        <div class="motion-caption" id="mp-caption">${AV.esc(captions[0][1])}</div>
        <div class="flex items-center gap-2 wrap" style="padding:10px 14px;background:var(--surface);border-top:1px solid var(--border);">
          <button class="btn btn-sm btn-primary" id="mp-play-btn">⏸ Pause</button>
          <button class="btn btn-sm" id="mp-replay-btn">↺ Replay</button>
          <input type="range" id="mp-scrub" min="0" max="1000" value="0" style="flex:1;min-width:120px;" />
          <select class="select" id="mp-speed" style="width:auto;padding:4px 8px;font-size:12px;">
            <option value="0.5">0.5× Slow</option>
            <option value="1" selected>1× Normal</option>
            <option value="1.5">1.5× Fast</option>
          </select>
        </div>
      </div>`;

    const canvas = document.getElementById("mp-canvas");
    const ctx = canvas.getContext("2d");
    const capEl = document.getElementById("mp-caption");
    const scrubEl = document.getElementById("mp-scrub");
    const playBtn = document.getElementById("mp-play-btn");

    const draw = () => {
      AV.motion._renderSceneFrame(ctx, canvas.width, canvas.height, scene, progress);
      let activeCap = captions[0][1];
      for (const [t, txt] of captions) { if (progress >= t) activeCap = txt; }
      capEl.textContent = activeCap;
      scrubEl.value = String(Math.round(progress * 1000));
    };

    const tick = (now) => {
      const dt = Math.min(80, now - lastTs);
      lastTs = now;
      if (playing) {
        progress += (dt * speed) / durationMs;
        if (progress >= 1) { progress = 1; playing = false; playBtn.textContent = "▶ Play"; }
      }
      draw();
      AV.motion._raf = requestAnimationFrame(tick);
    };

    playBtn.addEventListener("click", () => {
      if (progress >= 1) progress = 0;
      playing = !playing;
      playBtn.textContent = playing ? "⏸ Pause" : "▶ Play";
      lastTs = performance.now();
    });
    document.getElementById("mp-replay-btn").addEventListener("click", () => {
      progress = 0; playing = true; playBtn.textContent = "⏸ Pause"; lastTs = performance.now();
    });
    scrubEl.addEventListener("input", () => {
      progress = Number(scrubEl.value) / 1000;
      draw();
    });
    document.getElementById("mp-speed").addEventListener("change", (e) => {
      speed = Number(e.target.value) || 1;
    });
    document.getElementById("mp-listen-btn").addEventListener("click", (e) => {
      AV.motion.speak(opts.narrationText || captions.map((x) => x[1]).join(". "), e.currentTarget);
    });

    draw();
    AV.motion._raf = requestAnimationFrame(tick);
  },
};
