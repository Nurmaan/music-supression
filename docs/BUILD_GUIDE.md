# Building Standalone Executable

## Overview

This guide shows how to build the Music Suppression application into a standalone `.exe` file that can run without Python installed.

## Quick Build (Windows)

### Option 1: Automatic Build
```bash
build.bat
```

### Option 2: Clean Build (if having issues)
```bash
build_clean.bat
```

### Option 3: Manual Build
```bash
.\venv\Scripts\activate
python build_exe.py
```

## What Gets Built

- **File:** `MusicSuppression.exe`
- **Size:** ~200-400 MB (includes TensorFlow and all dependencies)
- **Icon:** Uses your `wave-sound.png` file
- **Type:** Standalone executable (no Python required)

## Requirements

### System Requirements
- Windows 10/11
- At least 2 GB free disk space
- 4 GB RAM (for building)

### Software Requirements
- Python 3.11+ with virtual environment
- All dependencies installed (`pip install -r requirements.txt`)
- PyInstaller (auto-installed by build script)

## Build Process

The build script (`build_exe.py`) does the following:

1. **Checks PyInstaller** - Installs if missing
2. **Verifies icon file** - Ensures `wave-sound.png` exists
3. **Runs PyInstaller** with optimized settings:
   - `--onefile` - Single executable
   - `--windowed` - No console window (GUI only)
   - `--icon=wave-sound.png` - Your custom icon
   - `--hidden-import` - Includes all required modules
4. **Copies executable** to project root for easy access

## Build Settings

### PyInstaller Configuration
```python
--onefile                    # Single executable file
--windowed                   # No console window (GUI app)
--name=MusicSuppression      # Executable name
--icon=wave-sound.png        # Icon file
--add-data=wave-sound.png;.  # Include icon in bundle
--hidden-import=tensorflow   # Include TensorFlow
--collect-data=tensorflow    # Include TensorFlow data
```

### Included Modules
- TensorFlow (YAMNet model)
- TensorFlow Hub
- sounddevice (audio capture)
- soundfile (audio file support)
- numpy, scipy (signal processing)
- tkinter (GUI framework)
- resampy (audio resampling)

## Troubleshooting

### Build Fails with Import Errors
**Problem:** Missing dependencies

**Solution:**
```bash
.\venv\Scripts\activate
pip install -r requirements.txt
python build_exe.py
```

### Build Takes Too Long
**Problem:** PyInstaller analyzing dependencies

**Solution:** 
- Be patient (can take 5-15 minutes)
- Close other applications
- Ensure you have enough RAM

### Executable Too Large
**Problem:** File size > 500MB

**Solution:**
- This is normal for TensorFlow applications
- The file includes the entire ML model
- Consider using UPX compression (advanced)

### Executable Won't Run
**Problem:** Missing DLLs or permissions

**Solutions:**
1. **Run as Administrator**
2. **Check Windows Defender** - may block unknown executables
3. **Install Visual C++ Redistributable** if missing
4. **Check antivirus software** - may quarantine the file

### Icon Not Showing
**Problem:** Executable has default icon

**Solutions:**
1. **Ensure `wave-sound.png` exists** in project directory
2. **Use ICO format** instead of PNG (convert with online tool)
3. **Rebuild** after adding icon

## Advanced Build Options

### Custom Build Script
Edit `build_exe.py` to customize:

```python
# Change executable name
"--name=MyMusicApp",

# Add custom data files
"--add-data=config.ini;.",

# Exclude modules (reduce size)
"--exclude-module=matplotlib",

# Add version info
"--version-file=version.txt",
```

### UPX Compression (Reduce Size)
```bash
# Install UPX
# Download from: https://upx.github.io/

# Add to PyInstaller command
"--upx-dir=C:/path/to/upx"
```

### Debug Build (Keep Console)
Remove `--windowed` flag for debugging:

```python
# In build_exe.py, change:
"--windowed",  # Remove this line
```

## Distribution

### Sharing the Executable
1. **Test thoroughly** on your machine
2. **Zip the executable** with README
3. **Include requirements** (Windows 10+, etc.)
4. **Test on clean Windows machine**

### Installation Package
For professional distribution, consider:
- **Inno Setup** - Windows installer
- **NSIS** - Advanced installer
- **WiX Toolset** - Microsoft installer

## Performance

### Startup Time
- **First run:** 10-30 seconds (extracts files)
- **Subsequent runs:** 5-10 seconds
- **With SSD:** Faster startup

### Runtime Performance
- **Same as Python version** - no performance loss
- **Memory usage:** Similar to Python version
- **CPU usage:** Identical

## File Structure After Build

```
F:\Projects\Audio Bypass\
├── MusicSuppression.exe     # ← Your standalone app!
├── wave-sound.png          # Icon source
├── gui_settings.json       # Settings (auto-created)
├── build/                  # Build artifacts (can delete)
├── dist/                   # Build output (can delete)
└── MusicSuppression.spec   # PyInstaller spec (can delete)
```

## Testing the Executable

### Basic Test
1. **Double-click** `MusicSuppression.exe`
2. **GUI should open** with your icon
3. **Test device selection**
4. **Test filtering** (start with test audio)

### Full Test
1. **Configure devices** (CABLE Output → Speakers)
2. **Set latency mode** to "Low"
3. **Start filtering**
4. **Play YouTube video**
5. **Verify music suppression works**

## Cleanup

After successful build, you can delete:

```bash
# Remove build artifacts (saves ~1GB space)
rmdir /s build
rmdir /s dist
del MusicSuppression.spec

# Keep these:
MusicSuppression.exe    # Your app!
wave-sound.png         # Icon source
gui_settings.json      # User settings
```

## Version Control

Add to `.gitignore`:
```
# Build artifacts
build/
dist/
*.spec
MusicSuppression.exe
```

## Troubleshooting Build Issues

### Common Errors

**"No module named 'tensorflow'"**
```bash
.\venv\Scripts\activate
pip install tensorflow
```

**"Icon file not found"**
- Ensure `wave-sound.png` is in project root
- Check file permissions

**"PyInstaller command not found"**
```bash
pip install pyinstaller
```

**"Build failed with exit code 1"**
- Check error output
- Try clean build: `build_clean.bat`
- Ensure all dependencies installed

### Getting Help

1. **Check build output** for specific errors
2. **Try clean build** first
3. **Verify all dependencies** are installed
4. **Check PyInstaller documentation**

## Success Indicators

✅ **Build completes** without errors
✅ **MusicSuppression.exe created** (200-400MB)
✅ **Executable runs** and shows GUI
✅ **Icon displays** correctly
✅ **All features work** (devices, filtering, etc.)

---

**TL;DR:** Run `build.bat`, wait 5-15 minutes, get `MusicSuppression.exe`! 🎵

The executable will be a standalone app with your wave icon that anyone can run without installing Python.
