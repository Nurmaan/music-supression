# GUI User Guide

## Overview

The Music Suppression GUI provides an intuitive interface for configuring and controlling real-time music filtering with visual feedback.

![GUI Screenshot](gui_screenshot.png)

## Launching the GUI

### Windows
```bash
run_gui.bat
```

Or double-click `run_gui.bat` in Windows Explorer

### Manual Launch
```bash
.\venv\Scripts\activate
python gui.py
```

### 💾 Auto-Save Feature

Your settings are **automatically saved** when you close the GUI and **restored** when you launch it again!

**What's saved:**
- Selected input/output devices
- Music and speech thresholds
- Replacement audio file path

**Settings file:** `gui_settings.json` (see `SETTINGS.md` for details)

## Interface Sections

### 1. Audio Devices

#### Input Device (Listen)
Select the device to capture audio from:
- **CABLE Output** (VB-Audio Virtual Cable) - Recommended for system-wide filtering
- **Stereo Mix** - Built-in Windows loopback
- **Other input devices** - For specific use cases

**Tip:** Use CABLE Output for best results. See `SETUP_CABLE.md`

#### Output Device (Speakers)
Select where filtered audio should play:
- Your speakers
- Headphones
- Any audio output device

#### Refresh Devices Button
Click to refresh the device list if you plug/unplug audio devices while the GUI is open.

---

### 2. Detection Thresholds

#### Music Threshold (0.3 - 0.9)
- **Higher value** = Less sensitive to music (fewer false positives)
- **Lower value** = More aggressive music suppression
- **Default: 0.6** - Balanced for most use cases
- **Recommended range:** 0.5 - 0.7

**Examples:**
- `0.8` - Only suppress obvious music (may let background music through)
- `0.6` - Balanced (default)
- `0.4` - Aggressive (may suppress singing as music)

#### Speech Threshold (0.1 - 0.6)
- **Lower value** = More permissive for speech (fewer interruptions)
- **Higher value** = Stricter speech detection
- **Default: 0.3** - Good for clear speech
- **Recommended range:** 0.2 - 0.4

**Examples:**
- `0.2` - Very permissive (lets most audio through as "speech")
- `0.3` - Balanced (default)
- `0.5` - Strict (only clear speech passes through)

**Tip:** Adjust in real-time while filtering is active to find your sweet spot!

---

### 3. Replacement Audio

Instead of outputting silence when music is detected, you can play a looping audio file.

#### Use Cases:
- **White noise** - Mask silence with ambient sound
- **Nature sounds** - Ocean waves, rain, forest
- **Pink noise** - For focus/concentration
- **Custom audio** - Any sound you prefer during music

#### How to Use:
1. Click **Browse...** to select an audio file
2. Supported formats: WAV, MP3, OGG, FLAC
3. Audio will automatically loop when music is detected
4. Click **Clear** to remove and go back to silence

**Tip:** Keep files under 10 seconds for smooth looping

---

### 4. Control Buttons

#### ▶ Start Filtering
- Initializes the ML model (takes 2-3 seconds)
- Starts capturing and processing audio
- Button becomes disabled while running

#### ⏹ Stop Filtering
- Stops all audio processing
- Returns devices to normal operation
- Displays session statistics

---

### 5. Current Status

Real-time information about what's happening:

#### Status Indicator
- **⚫ Stopped** - Not running
- **🟡 Loading ML Model...** - Initializing (wait 2-3 seconds)
- **🟢 Running** - Active filtering

#### Classification
Shows current detection:
- **🔇 SILENCED | MUSIC (0.85)** - Music detected, outputting silence/replacement
- **🔊 PLAYING | SPEECH (0.72)** - Speech detected, passing through audio
- **🔊 PLAYING | OTHER (0.45)** - Other sound, passing through

#### Audio Levels
Visual progress bars showing:
- **Music Level** - Current music probability (0-100%)
- **Speech Level** - Current speech probability (0-100%)

Watch these bars move in real-time!

---

### 6. Session Statistics

Live counters showing:
- **Total** - Total audio chunks processed
- **Music** - Chunks classified as music
- **Speech** - Chunks classified as speech
- **Silence** - Chunks with no sound

**Note:** Each chunk is ~1 second of audio

---

### 7. Activity Log

Scrollable log showing:
- ✓ Device initialization
- ⚠ Warnings
- ✗ Errors
- Configuration changes
- Real-time classification details (in debug mode)

**Tip:** Scroll to see full history

---

## Typical Workflow

### System-Wide Music Filtering

1. **Setup VB-Audio Virtual Cable** (one-time)
   - Install CABLE from https://vb-audio.com/Cable/
   - Set "CABLE Input" as default playback device
   - See `SETUP_CABLE.md` for details

2. **Launch GUI**
   ```bash
   run_gui.bat
   ```

3. **Configure**
   - Input Device: Select "CABLE Output"
   - Output Device: Select your speakers/headphones
   - Adjust thresholds if needed (optional)
   - Add replacement audio (optional)

4. **Start Filtering**
   - Click **▶ Start Filtering**
   - Wait for "🟢 Running"

5. **Play Audio**
   - Play any music/video
   - Watch real-time classification
   - Music will be silenced/replaced
   - Speech will pass through

6. **Adjust Settings**
   - Move threshold sliders while running
   - Changes apply immediately
   - No need to restart

7. **Stop When Done**
   - Click **⏹ Stop Filtering**
   - View session statistics

---

## Tips & Tricks

### Finding the Right Threshold
1. Start with defaults (Music: 0.6, Speech: 0.3)
2. Play a video with both music and speech
3. Watch the Music/Speech level bars
4. Adjust thresholds based on what you see:
   - If music is getting through: Lower music threshold
   - If speech is being cut: Lower speech threshold
   - If too much is being cut: Raise music threshold

### Best Audio Quality
- Use CABLE Output (not Stereo Mix)
- Select "Windows WASAPI" devices when available
- Keep system volume at 80-100%
- Use high-quality output device

### Troubleshooting

**No audio captured:**
- Check input device is correct (CABLE Output or Stereo Mix)
- Ensure CABLE Input is default playback (for CABLE)
- See `SETUP_CABLE.md` or `SETUP_STEREO_MIX.md`

**Choppy audio:**
- Close other audio applications
- Select different device API (MME vs DirectSound vs WASAPI)
- Increase system resources (close background apps)

**Too aggressive filtering:**
- Increase Music Threshold (0.7 or 0.8)
- Decrease Speech Threshold (0.2)

**Not filtering enough:**
- Decrease Music Threshold (0.5 or 0.4)
- Increase Speech Threshold (0.4)

**Replacement audio sounds wrong:**
- Check file is in supported format (WAV recommended)
- Try shorter loop (< 5 seconds)
- Convert to 16kHz mono WAV for best results

---

## Settings Persistence

All your settings are **automatically saved** when you close the GUI!

### What Gets Saved
- ✓ Input device selection
- ✓ Output device selection  
- ✓ Music threshold value
- ✓ Speech threshold value
- ✓ Replacement audio file path

### Settings File Location
```
F:\Projects\Audio Bypass\gui_settings.json
```

### Reset to Defaults
Delete the settings file:
```bash
del gui_settings.json
```

See **`SETTINGS.md`** for complete documentation on settings management.

## Keyboard Shortcuts

Currently none, but you can:
- Use Tab to navigate between fields
- Use Space to click focused button
- Use Alt+F4 to close (will prompt if running and auto-save settings)

---

## Advanced: Config File

For advanced users, you can edit `config.py` to change:
- Default thresholds
- Buffer sizes
- Sample rates
- Device search priority

Changes require restarting the GUI.

---

## Comparison: GUI vs CLI

| Feature | GUI | CLI |
|---------|-----|-----|
| Device Selection | ✓ Dropdown | ✗ Auto-detect only |
| Threshold Adjustment | ✓ Real-time sliders | ✗ Edit config file |
| Replacement Audio | ✓ File browser | ✗ Not supported |
| Visual Feedback | ✓ Progress bars | ✗ Text only |
| Statistics | ✓ Live counters | ✓ On exit |
| Activity Log | ✓ Scrollable view | ✓ Console output |
| Ease of Use | ✓✓✓ Beginner-friendly | ✓ Power users |

**Recommendation:** Use GUI for ease of use and visual feedback. Use CLI for scripting/automation.

---

## Requirements

- Python 3.11+
- All dependencies from `requirements.txt`
- tkinter (included with Python on Windows)

---

## Known Limitations

- No audio preview of replacement file before starting
- Can't save/load configuration presets
- Single instance only (can't run multiple filters simultaneously)
- No per-application routing (use Windows sound settings for that)

---

## Future Features

Potential enhancements:
- [ ] Save/Load configuration presets
- [ ] Audio file preview
- [ ] Waveform visualization
- [ ] Spectrum analyzer
- [ ] Auto-threshold calibration
- [ ] Hotkey support
- [ ] System tray mode
- [ ] Dark mode

---

## Getting Help

1. Check this guide
2. See `SETUP_CABLE.md` for CABLE setup
3. See `README.md` for general information
4. Check Activity Log for errors
5. Run `test_audio_capture.py` to diagnose issues

---

## Example Configurations

### For Podcasts (Suppress Background Music)
- Music Threshold: 0.5
- Speech Threshold: 0.3
- Replacement: Silence or white noise

### For Movies (Dialogue Only)
- Music Threshold: 0.6
- Speech Threshold: 0.25
- Replacement: Low-volume ambient sound

### For Gaming (Cut All Music)
- Music Threshold: 0.4
- Speech Threshold: 0.4
- Replacement: Custom sound effect or silence

---

Enjoy your music-free audio! 🎵🔇

