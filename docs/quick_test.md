# Quick Test Results

## ✅ Configuration Complete!

**CABLE Output is detected and capturing audio successfully!**

### What's Working:
- ✓ VB-Audio Virtual Cable installed
- ✓ CABLE Output auto-detected by the app
- ✓ Audio is flowing: Apps → CABLE Input → CABLE Output → Our App
- ✓ Audio level: Peak 0.0301 (good signal level)

### Next Steps:

1. **Run the Music Suppression App:**
   ```bash
   run.bat
   ```
   or
   ```bash
   .\venv\Scripts\activate
   python main.py
   ```

2. **Play some music or video with both music and speech**

3. **Watch the console output:**
   - You should see lines like:
     ```
     🔇 SILENCED | Label: music    | Music: 0.85 | Speech: 0.12
     🔊 PLAYING  | Label: speech   | Music: 0.15 | Speech: 0.72
     ```

4. **What to expect:**
   - When music plays → App shows "🔇 SILENCED" and outputs silence
   - When speech plays → App shows "🔊 PLAYING" and passes audio through
   - The app processes audio in 1-second chunks

### Configuration Used:
- **Input Device:** CABLE Output (VB-Audio Virtual Cable)
- **Playback Device:** CABLE Input (set as Windows default)
- **Sample Rate:** 16kHz (for YAMNet)
- **Chunk Duration:** 1.0 second
- **Music Threshold:** 0.6
- **Speech Threshold:** 0.3
- **Smoothing Window:** 5 frames

### Adjusting Sensitivity:

If the app is too aggressive or not aggressive enough, edit `config.py`:

```python
# Lower = more aggressive music suppression
MUSIC_THRESHOLD = 0.5  # Try values between 0.4-0.8

# Lower = more permissive for speech
SPEECH_THRESHOLD = 0.3  # Try values between 0.2-0.5

# Higher = more stable but slower to react
SMOOTHING_WINDOW = 5  # Try values between 3-10
```

### To Stop the App:
Press `Ctrl+C`

### To Return to Normal Audio:
1. Right-click speaker icon → "Sounds"
2. Playback tab → Right-click your normal speakers
3. "Set as Default Device"

(The app won't work anymore until you route audio through CABLE again)

