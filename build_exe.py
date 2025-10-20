"""
Build script for creating standalone executable.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def build_executable():
    """Build the GUI application into a standalone executable."""
    
    print("Building Music Suppression Application...")
    print("=" * 50)
    
    # Check if PyInstaller is installed
    try:
        import PyInstaller
        print(f"PyInstaller version: {PyInstaller.__version__}")
    except ImportError:
        print("Installing PyInstaller...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller>=6.0.0"], check=True)
        print("PyInstaller installed")
    
    # Check if icon file exists
    icon_path = "wave-sound.png"
    if not os.path.exists(icon_path):
        print(f"ERROR: Icon file not found: {icon_path}")
        print("Please make sure wave-sound.png is in the project directory")
        return False
    
    # PyInstaller command
    cmd = [
        "pyinstaller",
        "--onefile",                    # Single executable file
        "--windowed",                   # No console window (GUI app)
        "--name=MusicSuppression",      # Executable name
        f"--icon={icon_path}",         # Icon file
        "--add-data=wave-sound.png;.",  # Include icon in bundle
        "--hidden-import=tensorflow",
        "--hidden-import=tensorflow_hub",
        "--hidden-import=sounddevice",
        "--hidden-import=soundfile",
        "--hidden-import=numpy",
        "--hidden-import=scipy",
        "--hidden-import=resampy",
        "--hidden-import=tkinter",
        "--hidden-import=tkinter.ttk",
        "--hidden-import=tkinter.filedialog",
        "--hidden-import=tkinter.messagebox",
        "--collect-data=tensorflow",
        "--collect-data=tensorflow_hub",
        "gui.py"                        # Main script
    ]
    
    print("Running PyInstaller...")
    print(f"Command: {' '.join(cmd)}")
    print()
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("Build completed successfully!")
        
        # Check if executable was created
        exe_path = "dist/MusicSuppression.exe"
        if os.path.exists(exe_path):
            size_mb = os.path.getsize(exe_path) / (1024 * 1024)
            print(f"Executable created: {exe_path}")
            print(f"File size: {size_mb:.1f} MB")
            
            # Copy to root directory for easy access
            root_exe = "MusicSuppression.exe"
            shutil.copy2(exe_path, root_exe)
            print(f"Copied to: {root_exe}")
            
            print("\nBuild complete!")
            print(f"You can now run: {root_exe}")
            return True
        else:
            print("ERROR: Executable not found after build")
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"Build failed: {e}")
        if e.stdout:
            print("STDOUT:", e.stdout)
        if e.stderr:
            print("STDERR:", e.stderr)
        return False

def clean_build():
    """Clean build artifacts."""
    dirs_to_remove = ["build", "dist", "__pycache__"]
    files_to_remove = ["*.spec"]
    
    print("Cleaning build artifacts...")
    
    for dir_name in dirs_to_remove:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"✓ Removed {dir_name}/")
    
    import glob
    for pattern in files_to_remove:
        for file_path in glob.glob(pattern):
            os.remove(file_path)
            print(f"✓ Removed {file_path}")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Build Music Suppression executable")
    parser.add_argument("--clean", action="store_true", help="Clean build artifacts first")
    
    args = parser.parse_args()
    
    if args.clean:
        clean_build()
        print()
    
    success = build_executable()
    
    if not success:
        print("\nBuild failed. Check the errors above.")
        sys.exit(1)
    else:
        print("\nReady to use! Double-click MusicSuppression.exe to run the app.")
