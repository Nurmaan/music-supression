# VB-Audio Virtual Cable Setup Guide

VB-Audio Virtual Cable is a more reliable alternative to Stereo Mix for capturing system audio.

## What is VB-Audio Virtual Cable?

It creates virtual audio devices that allow you to route audio between applications. Unlike Stereo Mix, it works on all systems and doesn't depend on your sound card supporting loopback.

## Installation

1. **Download**: https://vb-audio.com/Cable/
2. **Install** the driver (you may need to restart)
3. **Done!** Two new devices will appear:
   - **CABLE Input** (VB-Audio Virtual Cable) - Playback device
   - **CABLE Output** (VB-Audio Virtual Cable) - Recording device

## Configuration for Music Suppression App

### Method 1: System-Wide Audio Routing (Recommended)

This routes ALL system audio through the app:

1. **Set CABLE Input as Default Playback Device:**
   - Right-click speaker icon → "Sounds"
   - Go to "Playback" tab
   - Right-click **"CABLE Input (VB-Audio Virtual Cable)"**
   - Select **"Set as Default Device"** ✓

2. **The app will automatically detect CABLE Output** and capture from it

3. **You'll hear audio through the app's output** (your speakers)

**Diagram:**
```
[Your Apps] → CABLE Input → CABLE Output → [This App] → Your Speakers
                (virtual)      (capture)     (process)
```

### Method 2: Per-Application Routing

Route only specific apps (e.g., Spotify, YouTube) through the filter:

1. **Keep your normal speakers as default**
2. **For each app you want to filter:**
   - Windows 11: Settings → System → Sound → Advanced → Volume Mixer
   - Windows 10: Settings → System → Sound → App volume and device preferences
   - Find your app (e.g., Chrome, Spotify)
   - Set its output to **"CABLE Input"**

3. **The app captures from CABLE Output** (auto-detected)

**Diagram:**
```
[Filtered Apps] → CABLE Input → CABLE Output → [This App] → Your Speakers
[Other Apps] → Your Speakers directly (bypasses filter)
```

## Verification

### Test 1: Check Device Detection
```bash
.\venv\Scripts\activate
python main.py --list-devices
```

You should see:
- `CABLE Output (VB-Audio Virtual Cable)` with "X in, 0 out" - This is what we capture FROM ✓
- `CABLE Input (VB-Audio Virtual Cable)` with "0 in, X out" - This is what apps play TO ✓

### Test 2: Test Audio Capture
```bash
.\venv\Scripts\activate
python test_audio_capture.py
```

1. Play some music
2. You should see "AUDIO IS BEING CAPTURED SUCCESSFULLY!"

If you see "NO AUDIO DETECTED", make sure:
- CABLE Input is set as playback device (for system-wide) OR
- Your music app is set to output to CABLE Input (for per-app)

## Running the Music Suppression App

### Option 1: System-Wide Filtering
```bash
run.bat
```

All audio → filtered → speakers

### Option 2: Per-App Filtering
```bash
run.bat
```

Only selected apps → filtered → speakers
Other apps → directly to speakers

## Advantages over Stereo Mix

✓ Works on ALL Windows systems (doesn't require sound card support)
✓ More reliable and stable
✓ Better audio quality
✓ Can route specific apps (per-app filtering)
✓ No driver compatibility issues
✓ Lower latency

## Troubleshooting

### No sound output when using CABLE
**Problem:** You set CABLE Input as default but hear nothing

**Solution:** The app needs to be running! CABLE just routes audio, the app processes and outputs it.
1. Start the app: `run.bat`
2. Play audio
3. You should hear it through your speakers

### App says "No loopback device found"
**Problem:** App can't find CABLE Output

**Solution:** 
1. Make sure Virtual Cable is installed
2. Check `python main.py --list-devices` shows CABLE devices
3. If still not working, manually configure in `config.py`:
   ```python
   LOOPBACK_DEVICE = "CABLE Output"
   ```

### Audio is choppy or laggy
**Problem:** High latency or stuttering

**Solution:**
1. Close other audio applications
2. Increase buffer size in `config.py`:
   ```python
   CHUNK_DURATION = 1.5  # Increase from 1.0
   ```

### Want to use normal speakers again
**Problem:** Forgot how to switch back

**Solution:**
1. Right-click speaker icon → "Sounds"
2. Playback tab → Right-click your normal speakers
3. "Set as Default Device"

## Uninstall

If you want to remove VB-Audio Virtual Cable:
1. Control Panel → Programs → Uninstall
2. Find "VB-Audio Virtual Cable"
3. Uninstall and restart

## Summary

**Quick Setup:**
1. Install VB-Audio Virtual Cable
2. Set "CABLE Input" as default playback device
3. Run `run.bat`
4. Play music - it will be filtered automatically!

**To go back to normal:**
- Set your regular speakers as default playback device
- The app will stop working (no audio routed through CABLE)

