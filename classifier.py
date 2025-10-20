"""
ClassifierService: YAMNet integration for audio classification.
Loads the YAMNet model and performs inference on audio chunks to classify them as music, speech, or other.
"""

import numpy as np
import tensorflow as tf
import tensorflow_hub as hub
from typing import Dict, Tuple
import logging
import csv

import config

logger = logging.getLogger(__name__)


class ClassifierService:
    """Handles audio classification using Google's YAMNet model."""
    
    def __init__(self):
        """Initialize the YAMNet model and class mappings."""
        logger.info("Initializing YAMNet classifier...")
        
        # Load YAMNet model from TensorFlow Hub
        try:
            self.model = hub.load(config.YAMNET_MODEL_URL)
            logger.info("YAMNet model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load YAMNet model: {e}")
            raise
        
        # Get class names from the model
        try:
            # Try to get class_map_path from the model
            class_map_path = self.model.class_map_path().numpy().decode('utf-8')
            self.class_names = self._load_class_names(class_map_path)
            logger.info(f"Loaded {len(self.class_names)} class names from YAMNet")
        except Exception as e:
            logger.warning(f"Could not load class names from model: {e}")
            # Fallback: download class names from YAMNet repo
            self.class_names = self._load_class_names_from_url()
        
        # Create indices for music and speech classes
        self.music_indices = self._get_class_indices(config.MUSIC_CLASSES)
        self.speech_indices = self._get_class_indices(config.SPEECH_CLASSES)
        
        logger.info(f"Found {len(self.music_indices)} music classes and {len(self.speech_indices)} speech classes")
    
    def _load_class_names(self, class_map_csv_path):
        """Load class names from CSV file."""
        class_names = []
        with open(class_map_csv_path, 'r') as f:
            reader = csv.reader(f)
            next(reader)  # Skip header
            for row in reader:
                if len(row) >= 2:
                    class_names.append(row[2] if len(row) > 2 else row[1])
        return class_names
    
    def _load_class_names_from_url(self):
        """Fallback: Download class names from YAMNet GitHub repository."""
        import urllib.request
        logger.info("Downloading YAMNet class names from GitHub...")
        
        url = "https://raw.githubusercontent.com/tensorflow/models/master/research/audioset/yamnet/yamnet_class_map.csv"
        
        try:
            class_names = []
            with urllib.request.urlopen(url) as response:
                lines = response.read().decode('utf-8').split('\n')
                reader = csv.reader(lines)
                next(reader)  # Skip header
                for row in reader:
                    if len(row) >= 3:
                        class_names.append(row[2])  # Display name
            
            logger.info(f"Downloaded {len(class_names)} class names")
            return class_names
        except Exception as e:
            logger.error(f"Failed to download class names: {e}")
            raise RuntimeError("Could not load YAMNet class names. Please check your internet connection.")
    
    def _get_class_indices(self, class_list):
        """Get indices of classes that match the given list."""
        indices = []
        for i, class_name in enumerate(self.class_names):
            if class_name in class_list:
                indices.append(i)
        return indices
    
    def classify(self, audio_data: np.ndarray) -> Tuple[str, float, Dict[str, float]]:
        """
        Classify an audio chunk.
        
        Args:
            audio_data: Audio samples as numpy array (float32, mono, 16kHz)
        
        Returns:
            Tuple of (label, confidence, probabilities_dict)
            - label: "music", "speech", "silence", or "other"
            - confidence: probability score (0-1)
            - probabilities_dict: detailed probabilities for each category
        """
        try:
            # Ensure audio is in correct format
            if audio_data.dtype != np.float32:
                audio_data = audio_data.astype(np.float32)
            
            # Ensure audio is 1D
            if len(audio_data.shape) > 1:
                audio_data = audio_data.flatten()
            
            # Check if audio is silence (very low amplitude)
            if np.max(np.abs(audio_data)) < 0.01:
                return "silence", 1.0, {"silence": 1.0, "music": 0.0, "speech": 0.0, "other": 0.0}
            
            # Run YAMNet inference
            scores, _, _ = self.model(audio_data)
            
            # scores shape: (num_patches, num_classes)
            # Average scores across all time patches
            mean_scores = np.mean(scores.numpy(), axis=0)
            
            # Calculate aggregate probabilities
            music_prob = np.max([mean_scores[i] for i in self.music_indices]) if self.music_indices else 0.0
            speech_prob = np.max([mean_scores[i] for i in self.speech_indices]) if self.speech_indices else 0.0
            
            # Determine dominant class
            if music_prob > config.MUSIC_THRESHOLD and music_prob > speech_prob:
                label = "music"
                confidence = music_prob
            elif speech_prob > config.SPEECH_THRESHOLD:
                label = "speech"
                confidence = speech_prob
            else:
                label = "other"
                confidence = max(music_prob, speech_prob)
            
            probabilities = {
                "music": float(music_prob),
                "speech": float(speech_prob),
                "other": float(1.0 - max(music_prob, speech_prob)),
                "silence": 0.0
            }
            
            if config.LOG_CLASSIFICATIONS:
                logger.debug(f"Classification: {label} (confidence: {confidence:.3f}) - Music: {music_prob:.3f}, Speech: {speech_prob:.3f}")
            
            return label, confidence, probabilities
            
        except Exception as e:
            logger.error(f"Classification error: {e}")
            return "other", 0.0, {"music": 0.0, "speech": 0.0, "other": 0.0, "silence": 0.0}
    
    def get_top_classes(self, audio_data: np.ndarray, top_k: int = 5) -> list:
        """
        Get top K predicted classes for debugging.
        
        Args:
            audio_data: Audio samples as numpy array
            top_k: Number of top classes to return
        
        Returns:
            List of (class_name, probability) tuples
        """
        try:
            if audio_data.dtype != np.float32:
                audio_data = audio_data.astype(np.float32)
            
            if len(audio_data.shape) > 1:
                audio_data = audio_data.flatten()
            
            scores, _, _ = self.model(audio_data)
            mean_scores = np.mean(scores.numpy(), axis=0)
            
            top_indices = np.argsort(mean_scores)[-top_k:][::-1]
            
            return [(self.class_names[i], mean_scores[i]) for i in top_indices]
            
        except Exception as e:
            logger.error(f"Error getting top classes: {e}")
            return []

