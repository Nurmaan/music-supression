# How to Properly Setup Stereo Mix on Windows

## Problem
Stereo Mix is enabled but not capturing audio.

## Solution - Follow These Steps Carefully:

### Step 1: Open Sound Settings
1. **Right-click** the speaker icon in your taskbar (bottom-right)
2. Select **"Sounds"** or **"Sound settings"**
3. If you see "Sound settings", click **"More sound settings"** or **"Sound Control Panel"**

### Step 2: Configure Recording Devices
1. In the Sound window, click the **"Recording"** tab
2. You should see **"Stereo Mix"** in the list

### Step 3: Set Stereo Mix as Default
1. **Right-click** on **"Stereo Mix"**
2. Select **"Set as Default Device"** ✓ (IMPORTANT!)
3. A **green checkmark** should appear on the Stereo Mix icon

### Step 4: Adjust Stereo Mix Volume
1. **Right-click** on **"Stereo Mix"** again
2. Select **"Properties"**
3. Go to the **"Levels"** tab
4. Set the volume slider to **100%**
5. Make sure the speaker icon is **NOT muted** (click it if it shows a red X)
6. Click **"OK"**

### Step 5: Advanced Settings (If Still Not Working)
1. Right-click **"Stereo Mix"** → **"Properties"**
2. Go to the **"Advanced"** tab
3. Under "Default Format", try selecting:
   - **"2 channel, 16 bit, 48000 Hz (DVD Quality)"** or
   - **"2 channel, 16 bit, 44100 Hz (CD Quality)"**
4. **Uncheck** "Allow applications to take exclusive control"
5. Click **"Apply"** then **"OK"**

### Step 6: Test Again
1. **Play some audio** (music, YouTube video, etc.)
2. In the Recording tab, you should see the **green bars** moving next to Stereo Mix
3. If you see the bars moving, it's working!

### Step 7: Verify with Diagnostic Tool
Run the diagnostic tool while playing audio:
```bash
python test_audio_capture.py
```

## Alternative: Use VB-Audio Virtual Cable

If Stereo Mix still doesn't work, you can use VB-Audio Virtual Cable (free):
1. Download from: https://vb-audio.com/Cable/
2. Install it
3. Set "CABLE Output" as your default playback device
4. Use "CABLE Input" in the music suppression app

## Common Issues:

### Issue: Stereo Mix is grayed out
**Solution:** Some audio drivers don't support it. Try updating your Realtek audio drivers.

### Issue: Green bars don't move when audio plays
**Solution:** 
- Make sure Stereo Mix is set as DEFAULT device (not just enabled)
- Check the volume level is at 100%
- Restart your audio application after changing settings

### Issue: Error opening device
**Solution:** Close all other apps using the microphone (Discord, Zoom, etc.)

## Quick Test
1. Open the Recording tab in Sound settings
2. Play a YouTube video
3. Watch the green level bars next to Stereo Mix
4. If they move = working! ✓
5. If they don't move = follow steps above

