# Quick Start Guide

## 🚀 Get Started in 5 Minutes!

### Step 1: Install Dependencies
```bash
cd "F:\Projects\Audio Bypass"
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

### Step 2: Setup Audio Routing

**Option A: VB-Audio Virtual Cable (Recommended)**
1. Download and install: https://vb-audio.com/Cable/
2. Right-click speaker icon → "Sounds"
3. Playback tab → Right-click "CABLE Input" → "Set as Default Device"
4. Done! ✓

**Option B: Stereo Mix (Built-in)**
1. Right-click speaker icon → "Sounds"
2. Recording tab → Right-click "Stereo Mix" → Enable
3. Right-click "Stereo Mix" → "Set as Default Device"
4. Done! ✓

### Step 3: Launch the GUI
```bash
run_gui.bat
```

Or simply double-click `run_gui.bat`!

### Step 4: Configure
1. **Input Device:** Select "CABLE Output" (or "Stereo Mix")
2. **Output Device:** Select your speakers/headphones
3. Leave thresholds at default
4. (Optional) Add replacement audio file

### Step 5: Start Filtering!
1. Click **▶ Start Filtering**
2. Play some music or video
3. Watch music get suppressed! 🎵🔇

---

## What You'll See

### When Music Plays:
```
🔇 SILENCED | MUSIC (0.85)
Music Level: ████████████████░░░░░ 85%
Speech Level: ███░░░░░░░░░░░░░░░░░░ 15%
```
→ **You'll hear:** Silence (or replacement audio)

### When Speech Plays:
```
🔊 PLAYING | SPEECH (0.72)
Music Level: ███░░░░░░░░░░░░░░░░░░ 15%
Speech Level: ██████████████░░░░░░░ 72%
```
→ **You'll hear:** Normal audio (speech passes through)

---

## Troubleshooting

### ❌ "No audio detected"
**Fix:** Make sure CABLE Input (or Stereo Mix) is set as DEFAULT playback device

### ❌ "Can't hear anything"
**Fix:** The app needs to be running! Start filtering, then play audio

### ❌ "Import errors"
**Fix:** Activate venv first: `.\venv\Scripts\activate`

### ❌ "Music still playing"
**Fix:** Lower the Music Threshold slider (try 0.5)

### ❌ "Speech getting cut"
**Fix:** Lower the Speech Threshold slider (try 0.2)

---

## Tips for Best Results

✅ **Use CABLE Output** instead of Stereo Mix (more reliable)
✅ **Start with default thresholds** (Music: 0.6, Speech: 0.3)
✅ **Adjust while running** - sliders work in real-time!
✅ **Watch the level bars** - they show what's being detected
✅ **Use replacement audio** - less jarring than silence

---

## What It Does

```
[Your Apps/System Audio]
         ↓
   CABLE Input (or Stereo Mix)
         ↓
   🎵 YAMNet AI Classifier
         ↓
    ┌─────┴─────┐
    │           │
  MUSIC      SPEECH
    │           │
    ↓           ↓
 🔇SILENCE  🔊PLAY
    │           │
    └─────┬─────┘
         ↓
   Your Speakers
```

---

## Files Overview

| File | Purpose |
|------|---------|
| `run_gui.bat` | 🎨 Launch GUI (easiest) |
| `run.bat` | 💻 Launch CLI version |
| `test_audio_capture.py` | 🔧 Test if audio capture works |
| `gui.py` | GUI application code |
| `main.py` | CLI application code |
| `config.py` | Configuration settings |
| `GUI_GUIDE.md` | 📖 Detailed GUI documentation |
| `SETUP_CABLE.md` | 📖 VB-Audio Cable setup guide |

---

## Next Steps

1. **Read GUI_GUIDE.md** - Learn all features
2. **Experiment with thresholds** - Find your perfect settings
3. **Try replacement audio** - Add white noise, rain sounds, etc.
4. **Check the logs** - See what's being classified

---

## Need Help?

1. **Audio not working?** → Run `test_audio_capture.py`
2. **Setup issues?** → See `SETUP_CABLE.md` or `SETUP_STEREO_MIX.md`
3. **General questions?** → See `README.md`
4. **GUI features?** → See `GUI_GUIDE.md`

---

Enjoy your music-free experience! 🎉

