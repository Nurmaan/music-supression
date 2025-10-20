"""
Real-Time Music Suppression Application
Main entry point that orchestrates audio capture, classification, and playback.
"""

import logging
import time
import signal
import sys
import argparse
from collections import deque
import numpy as np

import config
from audio_capture import AudioCaptureService
from audio_output import AudioOutputService
from classifier import ClassifierService


class MusicSuppressionController:
    """Main controller coordinating capture, classification, and playback."""
    
    def __init__(self, debug: bool = False):
        """
        Initialize the music suppression controller.
        
        Args:
            debug: Enable debug logging
        """
        # Setup logging
        log_level = logging.DEBUG if debug else getattr(logging, config.LOG_LEVEL)
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        self.logger = logging.getLogger(__name__)
        
        # Initialize services
        self.logger.info("Initializing services...")
        
        try:
            # Classifier service (loads YAMNet)
            self.classifier = ClassifierService()
            
            # Audio services
            self.audio_output = AudioOutputService()
            self.audio_capture = AudioCaptureService(callback=self._on_audio_chunk)
            
            # State management
            self.classification_history = deque(maxlen=config.SMOOTHING_WINDOW)
            self.is_running = False
            
            # Statistics
            self.stats = {
                'total_chunks': 0,
                'music_chunks': 0,
                'speech_chunks': 0,
                'silence_chunks': 0,
                'other_chunks': 0,
                'start_time': None
            }
            
            self.logger.info("All services initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize services: {e}")
            raise
    
    def _on_audio_chunk(self, audio_data: np.ndarray):
        """
        Callback when a new audio chunk is captured.
        Classifies the audio and controls output accordingly.
        
        Args:
            audio_data: Captured audio chunk
        """
        try:
            # Classify the audio
            label, confidence, probabilities = self.classifier.classify(audio_data)
            
            # Add to history for smoothing
            self.classification_history.append(label)
            
            # Update statistics
            self.stats['total_chunks'] += 1
            self.stats[f'{label}_chunks'] = self.stats.get(f'{label}_chunks', 0) + 1
            
            # Determine smoothed classification (majority vote)
            if len(self.classification_history) >= min(config.SMOOTHING_WINDOW, 3):
                # Count occurrences
                label_counts = {}
                for lbl in self.classification_history:
                    label_counts[lbl] = label_counts.get(lbl, 0) + 1
                
                # Get most common label
                smoothed_label = max(label_counts, key=label_counts.get)
            else:
                smoothed_label = label
            
            # Control output based on classification
            should_silence = (smoothed_label == "music")
            self.audio_output.set_silence_mode(should_silence)
            
            # Queue audio for playback
            self.audio_output.play(audio_data)
            
            # Log classification
            if config.LOG_CLASSIFICATIONS:
                mode = "🔇 SILENCED" if should_silence else "🔊 PLAYING"
                self.logger.info(
                    f"{mode} | Label: {smoothed_label:8s} | "
                    f"Music: {probabilities['music']:.2f} | "
                    f"Speech: {probabilities['speech']:.2f} | "
                    f"Confidence: {confidence:.2f}"
                )
            
        except Exception as e:
            self.logger.error(f"Error processing audio chunk: {e}")
    
    def start(self):
        """Start the music suppression system."""
        if self.is_running:
            self.logger.warning("System already running")
            return
        
        try:
            self.logger.info("=" * 60)
            self.logger.info("Starting Real-Time Music Suppression")
            self.logger.info("=" * 60)
            
            # Start output first
            self.audio_output.start()
            
            # Then start capture
            self.audio_capture.start()
            
            self.is_running = True
            self.stats['start_time'] = time.time()
            
            self.logger.info("System running. Press Ctrl+C to stop.")
            self.logger.info("=" * 60)
            
        except Exception as e:
            self.logger.error(f"Failed to start system: {e}")
            self.stop()
            raise
    
    def stop(self):
        """Stop the music suppression system."""
        if not self.is_running:
            return
        
        self.logger.info("Stopping system...")
        self.is_running = False
        
        # Stop capture first
        self.audio_capture.stop()
        
        # Then stop output
        self.audio_output.stop()
        
        # Print statistics
        self._print_statistics()
        
        self.logger.info("System stopped")
    
    def _print_statistics(self):
        """Print runtime statistics."""
        if self.stats['start_time']:
            runtime = time.time() - self.stats['start_time']
            self.logger.info("=" * 60)
            self.logger.info("Session Statistics")
            self.logger.info("=" * 60)
            self.logger.info(f"Runtime: {runtime:.1f} seconds")
            self.logger.info(f"Total chunks processed: {self.stats['total_chunks']}")
            
            if self.stats['total_chunks'] > 0:
                for label in ['music', 'speech', 'silence', 'other']:
                    count = self.stats.get(f'{label}_chunks', 0)
                    percentage = (count / self.stats['total_chunks']) * 100
                    self.logger.info(f"  {label.capitalize():10s}: {count:5d} ({percentage:5.1f}%)")
            
            # Output statistics
            output_stats = self.audio_output.get_stats()
            if output_stats['total_chunks'] > 0:
                silence_pct = (output_stats['silenced_chunks'] / output_stats['total_chunks']) * 100
                self.logger.info(f"Audio silenced: {silence_pct:.1f}% of playback time")
            
            self.logger.info("=" * 60)
    
    def run(self):
        """Run the system indefinitely until interrupted."""
        try:
            self.start()
            
            # Keep running until interrupted
            while self.is_running:
                time.sleep(1.0)
                
        except KeyboardInterrupt:
            self.logger.info("\nReceived interrupt signal")
        except Exception as e:
            self.logger.error(f"Runtime error: {e}")
        finally:
            self.stop()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Real-Time Music Suppression Application',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                    # Run with default settings
  python main.py --debug            # Run with debug logging
  python main.py --list-devices     # List available audio devices

This application monitors system audio output, detects music vs. speech,
and suppresses only the music while letting voice through.
        """
    )
    
    parser.add_argument(
        '--debug',
        action='store_true',
        help='Enable debug logging'
    )
    
    parser.add_argument(
        '--list-devices',
        action='store_true',
        help='List available audio devices and exit'
    )
    
    args = parser.parse_args()
    
    # List devices if requested
    if args.list_devices:
        import sounddevice as sd
        print("\n=== Available Audio Devices ===\n")
        print(sd.query_devices())
        print("\n=== Host APIs ===\n")
        print(sd.query_hostapis())
        return 0
    
    # Create and run controller
    try:
        controller = MusicSuppressionController(debug=args.debug)
        
        # Setup signal handlers for graceful shutdown
        def signal_handler(sig, frame):
            controller.logger.info("\nShutdown signal received")
            controller.stop()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        # Run the system
        controller.run()
        
        return 0
        
    except Exception as e:
        logging.error(f"Fatal error: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(main())

