"""
GUI for Real-Time Music Suppression Application
Provides user-friendly interface for configuration and control.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import queue
import logging
import sounddevice as sd
import numpy as np
from pathlib import Path
import soundfile as sf
import json
import os

import config
from audio_capture import AudioCaptureService
from audio_output import AudioOutputService
from classifier import ClassifierService


class MusicSuppressionGUI:
    """Main GUI application window."""
    
    SETTINGS_FILE = "gui_settings.json"
    
    def __init__(self, root):
        """Initialize the GUI."""
        self.root = root
        self.root.title("Real-Time Music Suppression")
        self.root.geometry("800x700")
        self.root.resizable(True, True)
        
        # Set window icon if available
        try:
            if os.path.exists("wave-sound.png"):
                # Try to set icon (works on Windows)
                self.root.iconbitmap("wave-sound.png")
        except Exception:
            # Icon setting failed, continue without icon
            pass
        
        # State
        self.is_running = False
        self.classifier = None
        self.audio_capture = None
        self.audio_output = None
        self.replacement_audio = None
        self.replacement_audio_path = None
        
        # Statistics
        self.stats = {
            'total_chunks': 0,
            'music_chunks': 0,
            'speech_chunks': 0,
            'silence_chunks': 0,
        }
        
        # Status queue for thread-safe updates
        self.status_queue = queue.Queue()
        
        # Setup logging to GUI
        self.setup_logging()
        
        # Create UI
        self.create_widgets()
        
        # Load available devices
        self.refresh_devices()
        
        # Load saved settings
        self.load_settings()
        
        # Start status update loop
        self.update_status()
    
    def setup_logging(self):
        """Setup logging to capture messages in GUI."""
        self.log_handler = logging.Handler()
        self.log_handler.emit = self.log_message
        logging.getLogger().addHandler(self.log_handler)
    
    def log_message(self, record):
        """Handle log messages for GUI display."""
        try:
            msg = self.log_handler.format(record)
            self.status_queue.put(('log', msg))
        except Exception:
            pass
    
    def create_widgets(self):
        """Create all GUI widgets."""
        # Main container with padding
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="🎵 Music Suppression Control Panel", 
                               font=('Helvetica', 16, 'bold'))
        title_label.grid(row=0, column=0, pady=(0, 20))
        
        # Device Configuration Section
        self.create_device_section(main_frame, row=1)
        
        # Threshold Configuration Section
        self.create_threshold_section(main_frame, row=2)
        
        # Replacement Audio Section
        self.create_audio_section(main_frame, row=3)
        
        # Control Buttons
        self.create_control_section(main_frame, row=4)
        
        # Status Display
        self.create_status_section(main_frame, row=5)
        
        # Statistics Display
        self.create_stats_section(main_frame, row=6)
        
        # Log Display
        self.create_log_section(main_frame, row=7)
    
    def create_device_section(self, parent, row):
        """Create device selection section."""
        frame = ttk.LabelFrame(parent, text="Audio Devices", padding="10")
        frame.grid(row=row, column=0, sticky=(tk.W, tk.E), pady=5)
        frame.columnconfigure(1, weight=1)
        
        # Input Device
        ttk.Label(frame, text="Input Device (Listen):").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.input_device_var = tk.StringVar()
        self.input_device_combo = ttk.Combobox(frame, textvariable=self.input_device_var, 
                                               state='readonly', width=50)
        self.input_device_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        
        # Output Device
        output_label = ttk.Label(frame, text="Output Device (Speakers):\n⚠ Select REAL speakers, NOT CABLE Input!")
        output_label.grid(row=1, column=0, sticky=tk.W, pady=5)
        self.output_device_var = tk.StringVar()
        self.output_device_combo = ttk.Combobox(frame, textvariable=self.output_device_var,
                                                state='readonly', width=50)
        self.output_device_combo.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=5)
        
        # Refresh button
        self.refresh_btn = ttk.Button(frame, text="🔄 Refresh Devices", command=self.refresh_devices)
        self.refresh_btn.grid(row=2, column=1, sticky=tk.E, pady=5)
    
    def create_threshold_section(self, parent, row):
        """Create threshold configuration section."""
        frame = ttk.LabelFrame(parent, text="Detection Thresholds & Latency", padding="10")
        frame.grid(row=row, column=0, sticky=(tk.W, tk.E), pady=5)
        frame.columnconfigure(1, weight=1)
        
        # Latency Mode (most important for user experience)
        ttk.Label(frame, text="Latency Mode (affects delay):").grid(
            row=0, column=0, sticky=tk.W, pady=5)
        
        latency_frame = ttk.Frame(frame)
        latency_frame.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        
        self.latency_mode_var = tk.StringVar(value='low')
        latency_modes = [
            ("Ultra Low (250ms) - Fast, less accurate", "ultra_low"),
            ("Low (500ms) - Recommended for videos", "low"),
            ("Balanced (750ms) - Good accuracy", "balanced"),
            ("High Quality (1s) - Best accuracy", "high_quality"),
        ]
        
        for i, (label, mode) in enumerate(latency_modes):
            rb = ttk.Radiobutton(latency_frame, text=label, variable=self.latency_mode_var, 
                                value=mode, command=self.on_latency_change)
            rb.grid(row=i, column=0, sticky=tk.W, pady=2)
        
        # Music Threshold
        ttk.Label(frame, text="Music Threshold (higher = less sensitive):").grid(
            row=1, column=0, sticky=tk.W, pady=5)
        
        threshold_frame = ttk.Frame(frame)
        threshold_frame.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=5)
        threshold_frame.columnconfigure(0, weight=1)
        
        self.music_threshold_var = tk.DoubleVar(value=config.MUSIC_THRESHOLD)
        self.music_threshold_scale = ttk.Scale(threshold_frame, from_=0.3, to=0.9,
                                              variable=self.music_threshold_var,
                                              orient=tk.HORIZONTAL)
        self.music_threshold_scale.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        self.music_threshold_label = ttk.Label(threshold_frame, text=f"{config.MUSIC_THRESHOLD:.2f}")
        self.music_threshold_label.grid(row=0, column=1, padx=5)
        self.music_threshold_var.trace_add('write', self.update_music_threshold_label)
        
        # Speech Threshold
        ttk.Label(frame, text="Speech Threshold (lower = more permissive):").grid(
            row=2, column=0, sticky=tk.W, pady=5)
        
        speech_frame = ttk.Frame(frame)
        speech_frame.grid(row=2, column=1, sticky=(tk.W, tk.E), padx=5)
        speech_frame.columnconfigure(0, weight=1)
        
        self.speech_threshold_var = tk.DoubleVar(value=config.SPEECH_THRESHOLD)
        self.speech_threshold_scale = ttk.Scale(speech_frame, from_=0.1, to=0.6,
                                               variable=self.speech_threshold_var,
                                               orient=tk.HORIZONTAL)
        self.speech_threshold_scale.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        self.speech_threshold_label = ttk.Label(speech_frame, text=f"{config.SPEECH_THRESHOLD:.2f}")
        self.speech_threshold_label.grid(row=0, column=1, padx=5)
        self.speech_threshold_var.trace_add('write', self.update_speech_threshold_label)
    
    def create_audio_section(self, parent, row):
        """Create replacement audio section."""
        frame = ttk.LabelFrame(parent, text="Replacement Audio (plays during music)", padding="10")
        frame.grid(row=row, column=0, sticky=(tk.W, tk.E), pady=5)
        frame.columnconfigure(1, weight=1)
        
        # Audio file selection
        ttk.Label(frame, text="Audio File:").grid(row=0, column=0, sticky=tk.W, pady=5)
        
        audio_frame = ttk.Frame(frame)
        audio_frame.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        audio_frame.columnconfigure(0, weight=1)
        
        self.audio_file_var = tk.StringVar(value="<None - Output Silence>")
        audio_entry = ttk.Entry(audio_frame, textvariable=self.audio_file_var, state='readonly')
        audio_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(audio_frame, text="Browse...", command=self.browse_audio_file).grid(row=0, column=1)
        ttk.Button(audio_frame, text="Clear", command=self.clear_audio_file).grid(row=0, column=2, padx=5)
    
    def create_control_section(self, parent, row):
        """Create control buttons section."""
        frame = ttk.Frame(parent, padding="10")
        frame.grid(row=row, column=0, pady=10)
        
        self.start_btn = ttk.Button(frame, text="▶ Start Filtering", 
                                    command=self.start_filtering, style='Accent.TButton')
        self.start_btn.grid(row=0, column=0, padx=5)
        
        self.stop_btn = ttk.Button(frame, text="⏹ Stop Filtering", 
                                   command=self.stop_filtering, state='disabled')
        self.stop_btn.grid(row=0, column=1, padx=5)
    
    def create_status_section(self, parent, row):
        """Create status display section."""
        frame = ttk.LabelFrame(parent, text="Current Status", padding="10")
        frame.grid(row=row, column=0, sticky=(tk.W, tk.E), pady=5)
        frame.columnconfigure(1, weight=1)
        
        # Status label
        ttk.Label(frame, text="Status:").grid(row=0, column=0, sticky=tk.W)
        self.status_label = ttk.Label(frame, text="⚫ Stopped", font=('Helvetica', 10, 'bold'))
        self.status_label.grid(row=0, column=1, sticky=tk.W, padx=10)
        
        # Current classification
        ttk.Label(frame, text="Classification:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.classification_label = ttk.Label(frame, text="—")
        self.classification_label.grid(row=1, column=1, sticky=tk.W, padx=10)
        
        # Audio levels
        ttk.Label(frame, text="Music Level:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.music_level_progress = ttk.Progressbar(frame, mode='determinate', length=300)
        self.music_level_progress.grid(row=2, column=1, sticky=(tk.W, tk.E), padx=10)
        
        ttk.Label(frame, text="Speech Level:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.speech_level_progress = ttk.Progressbar(frame, mode='determinate', length=300)
        self.speech_level_progress.grid(row=3, column=1, sticky=(tk.W, tk.E), padx=10)
    
    def create_stats_section(self, parent, row):
        """Create statistics display section."""
        frame = ttk.LabelFrame(parent, text="Session Statistics", padding="10")
        frame.grid(row=row, column=0, sticky=(tk.W, tk.E), pady=5)
        
        stats_frame = ttk.Frame(frame)
        stats_frame.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        self.stats_label = ttk.Label(stats_frame, text="Total: 0 | Music: 0 | Speech: 0 | Silence: 0")
        self.stats_label.grid(row=0, column=0)
    
    def create_log_section(self, parent, row):
        """Create log display section."""
        frame = ttk.LabelFrame(parent, text="Activity Log", padding="5")
        frame.grid(row=row, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
        
        # Make this section expandable
        parent.rowconfigure(row, weight=1)
        
        # Text widget with scrollbar
        scroll = ttk.Scrollbar(frame)
        scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        self.log_text = tk.Text(frame, height=8, width=70, yscrollcommand=scroll.set,
                               state='disabled', wrap=tk.WORD)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scroll.config(command=self.log_text.yview)
    
    def update_music_threshold_label(self, *args):
        """Update music threshold label."""
        value = self.music_threshold_var.get()
        self.music_threshold_label.config(text=f"{value:.2f}")
    
    def update_speech_threshold_label(self, *args):
        """Update speech threshold label."""
        value = self.speech_threshold_var.get()
        self.speech_threshold_label.config(text=f"{value:.2f}")
    
    def on_latency_change(self):
        """Handle latency mode change."""
        mode = self.latency_mode_var.get()
        chunk_duration, smoothing = config.LATENCY_PRESETS[mode]
        
        # Update config
        config.CHUNK_DURATION = chunk_duration
        config.SMOOTHING_WINDOW = smoothing
        config.BUFFER_SIZE = int(config.SAMPLE_RATE * chunk_duration)
        
        # Log the change
        self.add_log(f"Latency mode: {mode} (chunk: {chunk_duration}s, smoothing: {smoothing})")
        
        # If running, warn user to restart
        if self.is_running:
            self.add_log("⚠ Restart filtering for latency change to take effect")
    
    def refresh_devices(self):
        """Refresh available audio devices."""
        try:
            devices = sd.query_devices()
            
            # Input devices (for capture)
            input_devices = []
            for i, device in enumerate(devices):
                if device['max_input_channels'] > 0:
                    input_devices.append(f"[{i}] {device['name']}")
            
            self.input_device_combo['values'] = input_devices
            
            # Try to select CABLE Output or Stereo Mix by default
            for i, dev_str in enumerate(input_devices):
                if 'cable output' in dev_str.lower() or 'stereo mix' in dev_str.lower():
                    self.input_device_combo.current(i)
                    break
            else:
                if input_devices:
                    self.input_device_combo.current(0)
            
            # Output devices (for playback)
            output_devices = []
            for i, device in enumerate(devices):
                if device['max_output_channels'] > 0:
                    # Mark devices to avoid (CABLE devices are for routing, not final output)
                    name = device['name']
                    if 'cable' in name.lower():
                        name = name + " ⚠ (Not for output!)"
                    output_devices.append(f"[{i}] {name}")
            
            self.output_device_combo['values'] = output_devices
            
            # Select default output (but warn if it's CABLE)
            default_output = sd.query_devices(kind='output')
            selected_index = 0
            for i, dev_str in enumerate(output_devices):
                if default_output['name'] in dev_str:
                    selected_index = i
                    # Warn if default is CABLE
                    if 'cable' in dev_str.lower():
                        self.add_log("⚠ WARNING: Default output is CABLE - select your REAL speakers instead!")
                    break
            
            if output_devices:
                self.output_device_combo.current(selected_index)
            
            self.add_log("✓ Devices refreshed successfully")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to refresh devices: {e}")
            self.add_log(f"✗ Error refreshing devices: {e}")
    
    def browse_audio_file(self):
        """Browse for replacement audio file."""
        filename = filedialog.askopenfilename(
            title="Select Replacement Audio File",
            filetypes=[
                ("Audio Files", "*.wav *.mp3 *.ogg *.flac"),
                ("WAV Files", "*.wav"),
                ("MP3 Files", "*.mp3"),
                ("All Files", "*.*")
            ]
        )
        
        if filename:
            try:
                # Try to load the audio file
                audio_data, sample_rate = sf.read(filename, dtype='float32')
                
                # Convert to mono if stereo
                if len(audio_data.shape) > 1:
                    audio_data = np.mean(audio_data, axis=1)
                
                # Resample to 16kHz if needed (simplified - just for validation)
                self.replacement_audio_path = filename
                self.replacement_audio = (audio_data, sample_rate)
                
                self.audio_file_var.set(Path(filename).name)
                self.add_log(f"✓ Loaded replacement audio: {Path(filename).name}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load audio file: {e}")
                self.add_log(f"✗ Error loading audio: {e}")
    
    def clear_audio_file(self):
        """Clear replacement audio file."""
        self.replacement_audio = None
        self.replacement_audio_path = None
        self.audio_file_var.set("<None - Output Silence>")
        self.add_log("Replacement audio cleared - will output silence")
    
    def start_filtering(self):
        """Start the audio filtering."""
        if self.is_running:
            return
        
        try:
            # Validate and prepare
            if not self._validate_devices():
                return
            
            self._update_config()
            self._log_startup_info()
            
            # Initialize services
            self._initialize_classifier()
            self._initialize_audio_services()
            
            # Update UI state
            self._set_running_state()
            
            self.add_log("✓ Filtering started successfully")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start filtering: {e}")
            self.add_log(f"✗ Error: {e}")
            self.stop_filtering()
    
    def _validate_devices(self):
        """Validate device selection."""
        input_idx = self.get_device_index(self.input_device_var.get())
        output_idx = self.get_device_index(self.output_device_var.get())
        
        if input_idx is None or output_idx is None:
            messagebox.showerror("Error", "Please select both input and output devices")
            return False
        
        self.selected_input_idx = input_idx
        self.selected_output_idx = output_idx
        return True
    
    def _update_config(self):
        """Update config with GUI values."""
        config.MUSIC_THRESHOLD = self.music_threshold_var.get()
        config.SPEECH_THRESHOLD = self.speech_threshold_var.get()
    
    def _log_startup_info(self):
        """Log startup information."""
        self.add_log("=" * 50)
        self.add_log("Starting Music Suppression...")
        self.add_log(f"Input: {self.input_device_var.get()}")
        self.add_log(f"Output: {self.output_device_var.get()}")
        self.add_log(f"Music Threshold: {config.MUSIC_THRESHOLD:.2f}")
        self.add_log(f"Speech Threshold: {config.SPEECH_THRESHOLD:.2f}")
        if self.replacement_audio:
            self.add_log(f"Replacement Audio: {Path(self.replacement_audio_path).name}")
        self.add_log("=" * 50)
    
    def _initialize_classifier(self):
        """Initialize the classifier."""
        self.status_label.config(text="🟡 Loading ML Model...")
        self.root.update()
        self.classifier = ClassifierService()
    
    def _initialize_audio_services(self):
        """Initialize audio capture and output services."""
        self.audio_output = AudioOutputService()
        self.audio_output.set_replacement_audio(self.replacement_audio)
        self.audio_output.start(output_device=self.selected_output_idx)
        
        self.audio_capture = AudioCaptureService(callback=self.on_audio_chunk)
        self.audio_capture.loopback_device = self.selected_input_idx
        self.audio_capture.start()
    
    def _set_running_state(self):
        """Set UI to running state."""
        self.is_running = True
        self.start_btn.config(state='disabled')
        self.stop_btn.config(state='normal')
        self.status_label.config(text="🟢 Running")
        self.stats = dict.fromkeys(self.stats, 0)
    
    def stop_filtering(self):
        """Stop the audio filtering."""
        if not self.is_running:
            return
        
        self.add_log("Stopping filtering...")
        
        # Stop services
        if self.audio_capture:
            self.audio_capture.stop()
            self.audio_capture = None
        
        if self.audio_output:
            self.audio_output.stop()
            self.audio_output = None
        
        # Update UI
        self.is_running = False
        self.start_btn.config(state='normal')
        self.stop_btn.config(state='disabled')
        self.status_label.config(text="⚫ Stopped")
        self.classification_label.config(text="—")
        self.music_level_progress['value'] = 0
        self.speech_level_progress['value'] = 0
        
        self.add_log("✓ Filtering stopped")
    
    def on_audio_chunk(self, audio_data):
        """Callback for audio chunk processing."""
        try:
            # Classify
            label, confidence, probs = self.classifier.classify(audio_data)
            
            # Update stats
            self.stats['total_chunks'] += 1
            self.stats[f'{label}_chunks'] = self.stats.get(f'{label}_chunks', 0) + 1
            
            # Determine if should silence
            should_silence = (label == "music")
            self.audio_output.set_silence_mode(should_silence)
            
            # Queue audio for playback
            self.audio_output.play(audio_data)
            
            # Update GUI (thread-safe)
            self.status_queue.put(('classification', {
                'label': label,
                'confidence': confidence,
                'probs': probs,
                'silenced': should_silence
            }))
            
        except Exception as e:
            self.add_log(f"Error processing audio: {e}")
    
    def get_device_index(self, device_str):
        """Extract device index from device string."""
        if not device_str:
            return None
        try:
            return int(device_str.split(']')[0].strip('['))
        except (ValueError, IndexError):
            return None
    
    def add_log(self, message):
        """Add message to log display."""
        self.status_queue.put(('log', message))
    
    def update_status(self):
        """Update GUI with status from queue."""
        try:
            while True:
                msg_type, data = self.status_queue.get_nowait()
                
                if msg_type == 'log':
                    self.log_text.config(state='normal')
                    self.log_text.insert(tk.END, data + '\n')
                    self.log_text.see(tk.END)
                    self.log_text.config(state='disabled')
                
                elif msg_type == 'classification':
                    label = data['label']
                    confidence = data['confidence']
                    probs = data['probs']
                    silenced = data['silenced']
                    
                    # Update classification display
                    mode = "🔇 SILENCED" if silenced else "🔊 PLAYING"
                    self.classification_label.config(
                        text=f"{mode} | {label.upper()} ({confidence:.2f})"
                    )
                    
                    # Update progress bars
                    self.music_level_progress['value'] = probs['music'] * 100
                    self.speech_level_progress['value'] = probs['speech'] * 100
                    
                    # Update statistics
                    total = self.stats['total_chunks']
                    music = self.stats.get('music_chunks', 0)
                    speech = self.stats.get('speech_chunks', 0)
                    silence = self.stats.get('silence_chunks', 0)
                    
                    self.stats_label.config(
                        text=f"Total: {total} | Music: {music} | Speech: {speech} | Silence: {silence}"
                    )
        
        except queue.Empty:
            pass
        
        # Schedule next update
        self.root.after(100, self.update_status)
    
    def load_settings(self):
        """Load saved settings from file."""
        try:
            if os.path.exists(self.SETTINGS_FILE):
                with open(self.SETTINGS_FILE, 'r') as f:
                    settings = json.load(f)
                
                # Restore thresholds
                if 'music_threshold' in settings:
                    self.music_threshold_var.set(settings['music_threshold'])
                if 'speech_threshold' in settings:
                    self.speech_threshold_var.set(settings['speech_threshold'])
                
                # Restore latency mode
                if 'latency_mode' in settings:
                    self.latency_mode_var.set(settings['latency_mode'])
                    self.on_latency_change()  # Apply the preset
                
                # Restore replacement audio
                if settings.get('replacement_audio_path'):
                    audio_path = settings['replacement_audio_path']
                    if os.path.exists(audio_path):
                        # Try to load the audio file
                        try:
                            audio_data, sample_rate = sf.read(audio_path, dtype='float32')
                            if len(audio_data.shape) > 1:
                                audio_data = np.mean(audio_data, axis=1)
                            
                            self.replacement_audio_path = audio_path
                            self.replacement_audio = (audio_data, sample_rate)
                            self.audio_file_var.set(Path(audio_path).name)
                            self.add_log(f"✓ Restored replacement audio: {Path(audio_path).name}")
                        except Exception as e:
                            self.add_log(f"⚠ Could not load saved audio file: {e}")
                
                # Restore device selections (do this after refresh_devices)
                # We'll try to match by device name since indices can change
                if 'input_device_name' in settings:
                    self._select_device_by_name(self.input_device_combo, settings['input_device_name'])
                
                if 'output_device_name' in settings:
                    self._select_device_by_name(self.output_device_combo, settings['output_device_name'])
                
                self.add_log("✓ Settings restored from previous session")
                
        except Exception as e:
            self.add_log(f"⚠ Could not load settings: {e}")
    
    def _select_device_by_name(self, combo, device_name):
        """Try to select a device by matching its name."""
        try:
            values = combo['values']
            for i, value in enumerate(values):
                # Match by partial name (since format is "[index] name")
                if device_name in value:
                    combo.current(i)
                    return True
        except Exception:
            pass
        return False
    
    def save_settings(self):
        """Save current settings to file."""
        try:
            settings = {
                'music_threshold': self.music_threshold_var.get(),
                'speech_threshold': self.speech_threshold_var.get(),
                'latency_mode': self.latency_mode_var.get(),
                'replacement_audio_path': self.replacement_audio_path,
                'input_device_name': self.input_device_var.get(),
                'output_device_name': self.output_device_var.get(),
                'version': '1.0'
            }
            
            with open(self.SETTINGS_FILE, 'w') as f:
                json.dump(settings, f, indent=2)
            
            self.add_log("✓ Settings saved")
            
        except Exception as e:
            self.add_log(f"⚠ Could not save settings: {e}")
    
    def on_closing(self):
        """Handle window closing."""
        # Save settings before closing
        self.save_settings()
        
        if self.is_running:
            if messagebox.askokcancel("Quit", "Filtering is active. Stop and quit?"):
                self.stop_filtering()
                self.root.destroy()
        else:
            self.root.destroy()


def main():
    """Main entry point for GUI."""
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    
    # Create and run GUI
    root = tk.Tk()
    app = MusicSuppressionGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()


if __name__ == '__main__':
    main()

