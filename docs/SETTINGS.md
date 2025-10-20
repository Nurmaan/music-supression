# Settings Persistence

## Overview

The GUI automatically saves your settings when you close it and restores them when you launch it again.

## What Gets Saved

### Device Settings
- **Input Device** - Your selected capture device (e.g., "CABLE Output")
- **Output Device** - Your selected playback device (e.g., "Speakers")

**Note:** Device selection is saved by name, not by index. This means settings will work even if device indices change (e.g., after unplugging/plugging devices).

### Threshold Settings
- **Music Threshold** - Your custom music detection threshold (default: 0.6)
- **Speech Threshold** - Your custom speech detection threshold (default: 0.3)

### Replacement Audio
- **Replacement Audio File Path** - Path to your selected audio file
- The file itself is NOT copied, only the path is saved
- If the file is moved or deleted, it won't load on next session

## Settings File Location

```
F:\Projects\Audio Bypass\gui_settings.json
```

This is a plain text JSON file you can view or edit manually if needed.

## Example Settings File

```json
{
  "music_threshold": 0.65,
  "speech_threshold": 0.25,
  "replacement_audio_path": "C:/Users/YourName/Music/white_noise.wav",
  "input_device_name": "[1] CABLE Output (VB-Audio Virtual ",
  "output_device_name": "[7] Speakers (AB13X USB Audio)",
  "version": "1.0"
}
```

## When Settings Are Saved

Settings are automatically saved when you:
- ✓ Close the GUI window (X button)
- ✓ Exit via Alt+F4
- ✓ Close after stopping filtering

**Not saved when:**
- ✗ Force-killing the app (Task Manager)
- ✗ System crash
- ✗ Power loss

## When Settings Are Loaded

Settings are automatically loaded when:
- ✓ GUI starts (`run_gui.bat` or `python gui.py`)
- ✓ After first-time setup

## Manual Settings Management

### View Current Settings
```bash
notepad gui_settings.json
```

Or open in any text editor.

### Delete Settings (Reset to Defaults)
```bash
del gui_settings.json
```

Next time you launch, you'll start fresh with:
- Music Threshold: 0.6
- Speech Threshold: 0.3
- No replacement audio
- Default devices

### Backup Settings
```bash
copy gui_settings.json gui_settings_backup.json
```

### Restore from Backup
```bash
copy gui_settings_backup.json gui_settings.json
```

## Device Selection Behavior

### First Launch (No Saved Settings)
1. Input Device → Auto-selects "CABLE Output" or "Stereo Mix" if found
2. Output Device → Auto-selects system default

### Subsequent Launches (With Saved Settings)
1. Input Device → Tries to match saved device name
2. Output Device → Tries to match saved device name
3. If saved device not found → Falls back to auto-selection
4. Warning logged if device couldn't be found

### Device Name Matching
- Matches by partial name (device indices can change)
- Example: Saved "[7] Speakers" will match "[19] Speakers" if index changed
- If multiple devices have similar names, matches the first one

## Troubleshooting

### Settings Not Saving
**Problem:** Changes aren't remembered next time

**Solutions:**
1. Make sure you close the GUI properly (don't force-kill)
2. Check write permissions in the project folder
3. Look for error messages in Activity Log
4. Manually check if `gui_settings.json` exists and has recent timestamp

### Wrong Device Selected
**Problem:** Saved device isn't being selected

**Solutions:**
1. Device may have been unplugged
2. Device name may have changed
3. Manually reselect and close GUI to save again
4. Check `gui_settings.json` to verify saved device names

### Replacement Audio Not Loading
**Problem:** Saved audio file doesn't load

**Solutions:**
1. File may have been moved or deleted
2. Check that path in `gui_settings.json` is correct
3. Use absolute paths (not relative) for audio files
4. Reselect the audio file and close GUI to save

### Want Fresh Start
**Problem:** Want to reset all settings to defaults

**Solution:**
```bash
del gui_settings.json
```

Then restart the GUI.

## Privacy & Security

### What's Stored
- Device names (visible in Windows)
- Threshold numbers
- File path to replacement audio

### What's NOT Stored
- Audio data itself
- Classification history
- Session statistics
- Activity logs
- Passwords or credentials

### File Security
- Plain text JSON (not encrypted)
- Stored locally only
- Not shared or uploaded anywhere
- Safe to delete anytime

## Advanced: Sharing Settings

### Export Settings for Another Computer
1. Copy `gui_settings.json` to USB drive
2. On other computer, place in same project folder
3. Update device names if needed (different hardware)

### Multiple Configurations
You can create multiple settings files:

```bash
# Save current as preset 1
copy gui_settings.json preset_podcast.json

# Save another as preset 2
copy gui_settings.json preset_movies.json

# Switch to preset 1
copy preset_podcast.json gui_settings.json

# Launch GUI (will use preset)
run_gui.bat
```

## Settings Validation

The GUI validates loaded settings:
- ✓ Threshold values must be numbers between 0.0 and 1.0
- ✓ Audio file must exist and be readable
- ✓ Device names must match available devices
- ⚠ Invalid values are ignored (defaults used instead)
- ⚠ Warnings logged for any issues

## Future Enhancements

Potential future features:
- [ ] Multiple named presets in GUI
- [ ] Import/Export settings via file dialog
- [ ] Cloud sync (optional)
- [ ] Encrypted sensitive settings
- [ ] Settings reset button in GUI
- [ ] Auto-backup before overwriting

---

**TL;DR:** Your settings auto-save when you close the GUI and auto-load when you open it. To reset, just delete `gui_settings.json`.

