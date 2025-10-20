# Real-Time Music Suppression Application

A desktop application that continuously monitors system audio output, detects whether the sound contains music or voice, and suppresses only the music while letting voice/speech through.

## Overview

Unlike simple muting, this app overrides the output stream, injecting silence when music is detected and restoring normal audio when it's not. Perfect for scenarios where you want to eliminate background music but keep dialogue or speech.

## Features

- **Real-time audio classification** using Google's YAMNet model
- **Selective suppression** - only silences music, not speech
- **Low latency** - targets < 300ms end-to-end latency
- **Smoothing algorithm** - prevents flickering between classifications
- **Detailed logging** - see what's being detected in real-time
- **Statistics tracking** - view session stats on exit

## Requirements

- **Operating System**: Windows 10+
- **Python**: 3.11 or higher
- **Audio Device**: VB-Audio Virtual Cable (recommended) or Stereo Mix
- **GUI**: Built-in tkinter (included with Python on Windows)

## Installation

### 1. Clone or Download

```bash
cd "F:\Projects\Audio Bypass"
```

### 2. Create Virtual Environment (Recommended)

```bash
python -m venv venv
```

### 3. Activate Virtual Environment

**Windows (PowerShell):**
```bash
.\venv\Scripts\activate
```

**Windows (CMD):**
```bash
venv\Scripts\activate
```

**Git Bash:**
```bash
source venv/Scripts/activate
```

### 4. Install Python Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- `sounddevice` - for loopback audio capture and playback
- `tensorflow` - to load and run YAMNet
- `tensorflow-hub` - to download YAMNet model
- `numpy` and `scipy` - for buffer and signal processing
- `soundfile` - for audio format handling

### 5. Enable and Configure Stereo Mix (Windows) ⚠️ IMPORTANT

For the app to capture system audio, you must properly configure Stereo Mix:

#### Quick Setup:
1. **Right-click** the speaker icon in taskbar → **"Sounds"**
2. Go to **"Recording"** tab
3. Right-click empty space → **"Show Disabled Devices"**
4. Find **"Stereo Mix"**
5. **Right-click** → **"Enable"**
6. **Right-click** → **"Set as Default Device"** ✓ (green checkmark should appear)
7. **Right-click** → **"Properties"** → **"Levels"** tab
8. Set volume to **100%** and ensure it's **not muted**
9. Click **"OK"**

#### Verify It's Working:
1. Play some audio (music, YouTube, etc.)
2. In the Recording tab, you should see **green bars moving** next to Stereo Mix
3. If bars are moving = it's working! ✓

**📖 Having trouble? See [SETUP_STEREO_MIX.md](SETUP_STEREO_MIX.md) for detailed troubleshooting.**

#### Test Audio Capture:
```bash
.\venv\Scripts\activate
python test_audio_capture.py
```
Play audio during the test. You should see "AUDIO IS BEING CAPTURED SUCCESSFULLY!"

## Usage

### 🎨 Graphical Interface (Recommended)

**Launch the GUI:**
```bash
run_gui.bat       # Windows - Double-click or run from terminal
```

**Or manually:**
```bash
.\venv\Scripts\activate
python gui.py
```

The GUI provides:
- 📟 Device selection (input/output)
- 🎚️ Threshold adjustment sliders
- 🎵 Replacement audio file support
- 📊 Real-time visualization
- 📈 Session statistics
- 📝 Activity logging
- 💾 Auto-save settings (devices, thresholds, audio file)

### 💻 Command-Line Interface

**Quick Start (Windows):**
```bash
run.bat           # Normal mode
run_debug.bat     # Debug mode with detailed logging
```

**Manual activation:**
```bash
.\venv\Scripts\activate
python main.py
```

### Basic CLI Usage

```bash
python main.py
```

This will:
1. Load the YAMNet model (first run downloads ~13MB)
2. Start capturing system audio
3. Classify audio in real-time
4. Suppress music while passing speech through

Press `Ctrl+C` to stop.

### Debug Mode

```bash
python main.py --debug
```

Shows detailed classification information for each audio chunk.

### List Audio Devices

```bash
python main.py --list-devices
```

Shows all available audio devices on your system.

## Configuration

Edit `config.py` to adjust:

```python
# Classification thresholds
MUSIC_THRESHOLD = 0.6      # Lower = more aggressive music suppression
SPEECH_THRESHOLD = 0.3     # Lower = more permissive for speech

# Audio settings
SAMPLE_RATE = 16000        # YAMNet requires 16kHz
CHUNK_DURATION = 1.0       # seconds per classification

# Smoothing
SMOOTHING_WINDOW = 5       # Number of predictions to average
```

## Architecture

```
[ System Output Audio ]
         │
         ▼
[ Loopback Capture ] (audio_capture.py)
         │
         ▼
[ Audio Buffer (1s chunks) ]
         │
         ▼
[ Classifier (YAMNet) ] (classifier.py)
         │
         ▼
[ Audio Gate ] (main.py)
  IF "Music" > threshold → output silence
  ELSE → output original audio
         │
         ▼
[ Output Stream ] (audio_output.py)
```

## Components

- **`main.py`** - Main entry point and controller
- **`audio_capture.py`** - System audio loopback capture
- **`classifier.py`** - YAMNet model integration
- **`audio_output.py`** - Playback and silencing control
- **`config.py`** - Configuration and constants
- **`requirements.txt`** - Python dependencies

## Performance

- **Latency**: < 300ms target (1 second chunk + processing)
- **CPU Usage**: ~30% on modern desktop CPU
- **Memory**: ~500MB (mostly TensorFlow model)

## Troubleshooting

### No loopback device found
- Enable "Stereo Mix" in Windows sound settings
- Use `--list-devices` to see available devices

### High CPU usage
- Increase `CHUNK_DURATION` in config.py
- Consider using ONNX runtime (uncomment in requirements.txt)

### Audio stuttering
- Check for other apps using high CPU
- Increase buffer sizes in config.py
- Close unnecessary background apps

### Classification not working well
- Adjust `MUSIC_THRESHOLD` and `SPEECH_THRESHOLD`
- Increase `SMOOTHING_WINDOW` for more stable results
- Try with debug mode to see what's being detected

### Import errors
- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Verify Python version is 3.11+: `python --version`

## Limitations

- Currently Windows-only (uses WASAPI loopback)
- Cannot distinguish per-application audio
- May occasionally misclassify singing as speech
- Requires enabled loopback device

## Future Enhancements

- [ ] GUI interface with real-time visualization
- [ ] Per-application audio filtering
- [ ] Custom model training for better accuracy
- [ ] Linux/macOS support
- [ ] ONNX model conversion for faster inference
- [ ] Adjustable latency/quality trade-offs

## License

This project uses:
- **YAMNet** - Apache 2.0 License (Google)
- **TensorFlow** - Apache 2.0 License

## Credits

Built using Google's YAMNet audio classification model:
https://tfhub.dev/google/yamnet/1

