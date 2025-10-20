"""
AudioOutputService: Playback and silencing control.
Plays either original audio or silence based on classification results.
"""

import sounddevice as sd
import numpy as np
import logging
import queue
import threading
from typing import Optional

import config

logger = logging.getLogger(__name__)


class AudioOutputService:
    """Handles audio playback with selective silencing."""
    
    def __init__(self):
        """Initialize the audio output service."""
        self.stream = None
        self.is_running = False
        self.output_queue = queue.Queue(maxsize=10)
        self.should_silence = False
        self.silence_lock = threading.Lock()
        
        # Replacement audio (plays during silence instead of zeros)
        self.replacement_audio = None
        self.replacement_sample_rate = None
        self.replacement_position = 0
        self.replacement_lock = threading.Lock()
        
        # Statistics
        self.total_chunks = 0
        self.silenced_chunks = 0
    
    def _audio_callback(self, outdata, frames, time_info, status):
        """
        Callback function for sounddevice output stream.
        
        Args:
            outdata: Output audio buffer to fill
            frames: Number of frames
            time_info: Timing information
            status: Status flags
        """
        if status:
            logger.warning(f"Audio output status: {status}")
        
        try:
            audio_data = self._get_audio_data()
            if audio_data is None:
                outdata.fill(0)
                return
            
            self._process_output(outdata, audio_data, frames)
            self.total_chunks += 1
            
        except Exception as e:
            logger.error(f"Error in output callback: {e}")
            outdata.fill(0)
    
    def _get_audio_data(self):
        """Get audio data from queue."""
        try:
            return self.output_queue.get_nowait()
        except queue.Empty:
            return None
    
    def _process_output(self, outdata, audio_data, frames):
        """Process and write audio to output buffer."""
        with self.silence_lock:
            should_silence = self.should_silence
        
        if should_silence:
            # Check if we have replacement audio
            with self.replacement_lock:
                if self.replacement_audio is not None:
                    replacement_chunk = self._get_replacement_chunk(frames)
                    self._write_to_output(outdata, replacement_chunk)
                else:
                    outdata.fill(0)
            self.silenced_chunks += 1
        else:
            audio_data = self._adjust_audio_length(audio_data, frames)
            self._write_to_output(outdata, audio_data)
    
    def _adjust_audio_length(self, audio_data, frames):
        """Ensure audio data matches required frame count."""
        if len(audio_data) != frames:
            if len(audio_data) < frames:
                audio_data = np.pad(audio_data, (0, frames - len(audio_data)))
            else:
                audio_data = audio_data[:frames]
        return audio_data
    
    def _write_to_output(self, outdata, audio_data):
        """Write audio data to output buffer."""
        if config.CHANNELS == 1:
            outdata[:, 0] = audio_data
        else:
            for i in range(config.CHANNELS):
                outdata[:, i] = audio_data
    
    def _get_replacement_chunk(self, frames):
        """Get a chunk of replacement audio (looping)."""
        if self.replacement_audio is None:
            return np.zeros(frames, dtype=np.float32)
        
        # Get chunk from replacement audio
        start_pos = self.replacement_position
        end_pos = start_pos + frames
        
        replacement_length = len(self.replacement_audio)
        
        if end_pos <= replacement_length:
            # Simple case: chunk fits within current audio
            chunk = self.replacement_audio[start_pos:end_pos]
            self.replacement_position = end_pos
        else:
            # Need to loop: take end of current + beginning
            first_part = self.replacement_audio[start_pos:]
            remaining = frames - len(first_part)
            second_part = self.replacement_audio[:remaining]
            chunk = np.concatenate([first_part, second_part])
            self.replacement_position = remaining
        
        # Loop back if we've reached the end
        if self.replacement_position >= replacement_length:
            self.replacement_position = 0
        
        return chunk.astype(np.float32)
    
    def set_replacement_audio(self, audio_data_tuple):
        """
        Set replacement audio to play during silence.
        
        Args:
            audio_data_tuple: Tuple of (audio_data, sample_rate) or None to disable
        """
        with self.replacement_lock:
            if audio_data_tuple is None:
                self.replacement_audio = None
                self.replacement_sample_rate = None
                self.replacement_position = 0
                logger.info("Replacement audio disabled - will output silence")
            else:
                audio_data, sample_rate = audio_data_tuple
                
                # Resample if needed
                if sample_rate != config.SAMPLE_RATE:
                    try:
                        import resampy
                        audio_data = resampy.resample(audio_data, sample_rate, config.SAMPLE_RATE)
                        logger.info(f"Resampled replacement audio from {sample_rate}Hz to {config.SAMPLE_RATE}Hz")
                    except ImportError:
                        logger.warning("resampy not available - using scipy for resampling")
                        from scipy import signal
                        num_samples = int(len(audio_data) * config.SAMPLE_RATE / sample_rate)
                        audio_data = signal.resample(audio_data, num_samples)
                
                # Ensure float32
                if audio_data.dtype != np.float32:
                    audio_data = audio_data.astype(np.float32)
                
                self.replacement_audio = audio_data
                self.replacement_sample_rate = config.SAMPLE_RATE
                self.replacement_position = 0
                
                duration = len(audio_data) / config.SAMPLE_RATE
                logger.info(f"Replacement audio loaded: {duration:.2f} seconds, will loop during silence")
    
    def start(self, output_device: Optional[int] = None):
        """
        Start the audio output stream.
        
        Args:
            output_device: Device index (None for default output)
        """
        if self.is_running:
            logger.warning("Audio output already running")
            return
        
        try:
            logger.info(f"Starting audio output (sample rate: {config.SAMPLE_RATE}Hz)")
            
            # Create output stream
            self.stream = sd.OutputStream(
                device=output_device,
                channels=config.CHANNELS,
                samplerate=config.SAMPLE_RATE,
                blocksize=config.BUFFER_SIZE,
                dtype=config.DTYPE,
                callback=self._audio_callback,
                latency='low'
            )
            
            self.stream.start()
            self.is_running = True
            
            logger.info("Audio output started successfully")
            
        except Exception as e:
            logger.error(f"Failed to start audio output: {e}")
            self.is_running = False
            raise
    
    def play(self, audio_data: np.ndarray):
        """
        Queue audio data for playback.
        
        Args:
            audio_data: Audio samples to play
        """
        if not self.is_running:
            logger.warning("Cannot play audio: output not running")
            return
        
        try:
            # Ensure correct format
            if audio_data.dtype != np.float32:
                audio_data = audio_data.astype(np.float32)
            
            # Add to queue (non-blocking)
            try:
                self.output_queue.put_nowait(audio_data)
            except queue.Full:
                logger.warning("Output queue full, dropping frame")
                
        except Exception as e:
            logger.error(f"Error queuing audio: {e}")
    
    def set_silence_mode(self, should_silence: bool):
        """
        Set whether to output silence or pass through audio.
        
        Args:
            should_silence: True to output silence, False to pass through
        """
        with self.silence_lock:
            if self.should_silence != should_silence:
                mode = "SILENCE" if should_silence else "PASS-THROUGH"
                logger.info(f"Audio output mode: {mode}")
                self.should_silence = should_silence
    
    def stop(self):
        """Stop the audio output stream."""
        if not self.is_running:
            return
        
        logger.info("Stopping audio output...")
        self.is_running = False
        
        if self.stream:
            try:
                self.stream.stop()
                self.stream.close()
            except Exception as e:
                logger.error(f"Error stopping output stream: {e}")
        
        # Log statistics
        if self.total_chunks > 0:
            silence_percentage = (self.silenced_chunks / self.total_chunks) * 100
            logger.info(f"Silenced {self.silenced_chunks}/{self.total_chunks} chunks ({silence_percentage:.1f}%)")
        
        logger.info("Audio output stopped")
    
    def get_stats(self):
        """Get playback statistics."""
        return {
            'total_chunks': self.total_chunks,
            'silenced_chunks': self.silenced_chunks,
            'is_silenced': self.should_silence,
            'is_running': self.is_running
        }

