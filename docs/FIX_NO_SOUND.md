# Fix: No Sound from Output Device

## Problem

You're not hearing any audio even though the app is running and classifying audio.

## Root Cause

The app is outputting audio to **CABLE Input** (the virtual cable) instead of your **real speakers**. This creates a loop:

```
Apps → CABLE Input → CABLE Output → [Your App] → CABLE Input (LOOP!)
                                           ↓
                                      NO SOUND! ✗
```

## Solution

### In the GUI:

1. **Output Device dropdown** - Select your REAL speakers/headphones, NOT "CABLE Input"

   **Good choices:**
   - ✓ "Speakers (AB13X USB Audio)" 
   - ✓ "Headphones (Soundcore Life P3i)"
   - ✓ "Speakers (Realtek HD Audio output)"
   - ✓ Any physical audio device

   **Bad choices:**
   - ✗ "CABLE Input" (this loops back to the app!)
   - ✗ "CABLE Output" (this is for capturing only)

2. **Input Device dropdown** - Keep as "CABLE Output" ✓

3. Click **Stop** then **Start** to restart with correct devices

## Correct Audio Flow

```
[Apps/System Audio]
        ↓
  CABLE Input (Virtual - Apps play TO here)
        ↓
  CABLE Output (Virtual - App captures FROM here)
        ↓
   [Your App - Classifies & Filters]
        ↓
  YOUR REAL SPEAKERS (Physical - You hear it here!)
        ↓
    🔊 SOUND! ✓
```

## Quick Test

Which device should you select? Run this test:

```bash
.\venv\Scripts\activate
python test_output.py
```

1. When asked for device index, try these:
   - Device **7** or **19** or **25**: "Speakers (AB13X USB Audio)"
   - Device **11** or **23** or **30**: "Headphones (Soundcore Life P3i)"
   
2. You should hear a **440 Hz beep**

3. Whichever device plays the beep → **Use that in the GUI output dropdown!**

## Step-by-Step Fix

### 1. Identify Your Speakers

Run the test to find which device number is your speakers:
```bash
python test_output.py
```

Type device number when prompted, listen for beep.

### 2. Update GUI

In the GUI window:
- **Output Device:** Select the device that played the beep
- **Input Device:** Keep "CABLE Output" 
- Click **Stop** (if running)
- Click **Start**

### 3. Verify

- Play a YouTube video
- You should now hear:
  - **During speech:** Normal audio ✓
  - **During music:** Silence (or replacement audio) ✓

## Why This Happens

When you set "CABLE Input" as Windows default playback device (for system-wide routing), the app's output ALSO goes there by default. You need to manually select your physical speakers in the GUI.

## Alternative Setup (Avoid This Issue)

If you want to avoid this confusion, use **per-app routing** instead:

1. **Keep your normal speakers as Windows default** (not CABLE Input)
2. **For specific apps only** (e.g., Chrome, Spotify):
   - Settings → Sound → App volume and device preferences
   - Set that app's output to "CABLE Input"
3. **In the GUI:**
   - Input: "CABLE Output"
   - Output: Your speakers (already default)
4. Now only selected apps route through the filter!

## Common Mistakes

| ✗ Wrong | ✓ Correct |
|---------|-----------|
| Output: CABLE Input | Output: Your Speakers |
| Output: CABLE Output | Output: Your Speakers |
| Input: Microphone | Input: CABLE Output |
| Input: CABLE Input | Input: CABLE Output |

## Verification Checklist

- [ ] Windows default playback: CABLE Input ✓
- [ ] GUI Input Device: CABLE Output ✓
- [ ] GUI Output Device: **Your Physical Speakers** ✓
- [ ] App is running (🟢 Running status)
- [ ] Playing audio in another app
- [ ] Hearing filtered audio from speakers ✓

If all checked, you should hear audio!

## Still No Sound?

1. **Check Windows volume mixer:**
   - Right-click speaker icon → Open Volume Mixer
   - Make sure Python/your app isn't muted
   - Volume should be 50%+

2. **Check speaker volume:**
   - Physical speaker volume up
   - Not muted in hardware

3. **Try different output device:**
   - Use test_output.py to find working device
   - Some devices may not work at 16kHz sample rate

4. **Check app logs:**
   - Look for "Audio output started successfully" ✓
   - Look for "Audio output mode: PASS-THROUGH" (should appear when speech plays)
   - No error messages

## Technical Details

The app outputs at:
- **16kHz sample rate** (required by YAMNet)
- **Mono (1 channel)** (converted from stereo input)
- **Float32 format**

Some devices may not support 16kHz. If you encounter issues:
1. Try different device types (MME vs DirectSound vs WASAPI)
2. Try devices that show "16000.0 Hz" in test_output.py
3. Check GUI activity log for errors

---

**TL;DR:** In the GUI, select your **REAL SPEAKERS** (not CABLE Input) in the Output Device dropdown, then restart filtering.

