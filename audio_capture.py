"""
AudioCaptureService: System audio loopback capture.
Continuously records system output using WASAPI loopback via sounddevice.
"""

import sounddevice as sd
import numpy as np
import logging
import queue
import threading
from typing import Optional, Callable

import config

logger = logging.getLogger(__name__)


class AudioCaptureService:
    """Handles capturing system audio output via loopback."""
    
    def __init__(self, callback: Optional[Callable] = None):
        """
        Initialize the audio capture service.
        
        Args:
            callback: Function to call with each captured audio chunk.
                     Signature: callback(audio_data: np.ndarray)
        """
        self.callback = callback
        self.stream = None
        self.is_running = False
        self.audio_queue = queue.Queue(maxsize=10)
        self.capture_thread = None
        
        # Find the default loopback device
        self.loopback_device = self._find_loopback_device()
        
        if self.loopback_device is None:
            logger.warning("No loopback device found. Will try default input device.")
    
    def _find_loopback_device(self) -> Optional[int]:
        """
        Find the loopback audio device (CABLE Input, Stereo Mix, etc.).
        
        Returns:
            Device index or None if not found
        """
        try:
            devices = sd.query_devices()
            
            # If specific device is configured
            if config.LOOPBACK_DEVICE is not None:
                # If it's an integer, use directly
                if isinstance(config.LOOPBACK_DEVICE, int):
                    if 0 <= config.LOOPBACK_DEVICE < len(devices):
                        device = devices[config.LOOPBACK_DEVICE]
                        logger.info(f"Using configured device: {device['name']} (index: {config.LOOPBACK_DEVICE})")
                        return config.LOOPBACK_DEVICE
                    else:
                        logger.error(f"Configured device index {config.LOOPBACK_DEVICE} is out of range")
                
                # If it's a string, search by name
                elif isinstance(config.LOOPBACK_DEVICE, str):
                    search_term = config.LOOPBACK_DEVICE.lower()
                    for i, device in enumerate(devices):
                        if search_term in device['name'].lower() and device['max_input_channels'] > 0:
                            logger.info(f"Found configured device: {device['name']} (index: {i})")
                            return i
                    logger.warning(f"Configured device '{config.LOOPBACK_DEVICE}' not found")
            
            # Auto-detect using priority list
            logger.info("Auto-detecting loopback device...")
            for priority_name in config.DEVICE_PRIORITY:
                search_term = priority_name.lower()
                for i, device in enumerate(devices):
                    device_name = device['name'].lower()
                    # Must be an input device
                    if device['max_input_channels'] > 0 and search_term in device_name:
                        logger.info(f"Found loopback device: {device['name']} (index: {i})")
                        logger.info(f"  Channels: {device['max_input_channels']}, Sample rate: {device['default_samplerate']} Hz")
                        return i
            
            # If no specific loopback device found, warn user
            logger.warning("No loopback device found! Please configure CABLE Input or Stereo Mix.")
            logger.warning("Using default input device as fallback (may not work)")
            return None
            
        except Exception as e:
            logger.error(f"Error finding loopback device: {e}")
            return None
    
    def _audio_callback(self, indata, frames, time_info, status):
        """
        Callback function for sounddevice stream.
        
        Args:
            indata: Input audio data
            frames: Number of frames
            time_info: Timing information
            status: Status flags
        """
        if status:
            logger.warning(f"Audio capture status: {status}")
        
        try:
            # Convert to mono if stereo
            if len(indata.shape) > 1:
                audio_data = np.mean(indata, axis=1)
            else:
                audio_data = indata.copy()
            
            # Convert to float32
            audio_data = audio_data.astype(np.float32)
            
            # Put in queue (non-blocking)
            try:
                self.audio_queue.put_nowait(audio_data.flatten())
            except queue.Full:
                logger.warning("Audio queue full, dropping frame")
                
        except Exception as e:
            logger.error(f"Error in audio callback: {e}")
    
    def start(self):
        """Start capturing audio from the loopback device."""
        if self.is_running:
            logger.warning("Audio capture already running")
            return
        
        try:
            logger.info(f"Starting audio capture (sample rate: {config.SAMPLE_RATE}Hz, chunk: {config.CHUNK_DURATION}s)")
            
            # Create input stream with loopback
            self.stream = sd.InputStream(
                device=self.loopback_device,
                channels=config.CHANNELS,
                samplerate=config.SAMPLE_RATE,
                blocksize=config.BUFFER_SIZE,
                dtype=config.DTYPE,
                callback=self._audio_callback,
                latency='low'
            )
            
            self.stream.start()
            self.is_running = True
            
            # Start processing thread
            self.capture_thread = threading.Thread(target=self._process_audio, daemon=True)
            self.capture_thread.start()
            
            logger.info("Audio capture started successfully")
            
        except Exception as e:
            logger.error(f"Failed to start audio capture: {e}")
            self.is_running = False
            raise
    
    def _process_audio(self):
        """Process captured audio chunks from the queue."""
        buffer = np.array([], dtype=np.float32)
        target_size = config.BUFFER_SIZE
        
        while self.is_running:
            try:
                # Get audio data from queue (with timeout)
                chunk = self.audio_queue.get(timeout=1.0)
                
                # Accumulate buffer
                buffer = np.concatenate([buffer, chunk])
                
                # Process when we have enough samples
                while len(buffer) >= target_size:
                    # Extract chunk
                    audio_chunk = buffer[:target_size]
                    buffer = buffer[target_size:]
                    
                    # Call the callback if provided
                    if self.callback:
                        try:
                            self.callback(audio_chunk)
                        except Exception as e:
                            logger.error(f"Error in capture callback: {e}")
                
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Error processing audio: {e}")
    
    def stop(self):
        """Stop capturing audio."""
        if not self.is_running:
            return
        
        logger.info("Stopping audio capture...")
        self.is_running = False
        
        if self.stream:
            try:
                self.stream.stop()
                self.stream.close()
            except Exception as e:
                logger.error(f"Error stopping stream: {e}")
        
        # Wait for processing thread to finish
        if self.capture_thread and self.capture_thread.is_alive():
            self.capture_thread.join(timeout=2.0)
        
        logger.info("Audio capture stopped")
    
    def get_device_info(self):
        """Get information about the current capture device."""
        try:
            if self.loopback_device is not None:
                return sd.query_devices(self.loopback_device)
            else:
                return sd.query_devices(kind='input')
        except Exception as e:
            logger.error(f"Error getting device info: {e}")
            return None

