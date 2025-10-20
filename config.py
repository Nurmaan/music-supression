"""
Configuration file for the Real-Time Music Suppression Application.
Contains all constants and thresholds used throughout the application.
"""

# Audio Processing Settings
SAMPLE_RATE = 16000  # Hz - YAMNet requires 16kHz
CHUNK_DURATION = 0.5  # seconds - duration of each audio chunk (lower = less delay, less accurate)
CHANNELS = 1  # mono audio
DTYPE = 'float32'  # audio data type for processing

# Latency Presets (chunk_duration, smoothing_window)
LATENCY_PRESETS = {
    'ultra_low': (0.25, 2),   # ~250ms delay, less accurate
    'low': (0.5, 3),           # ~500ms delay, balanced (recommended)
    'balanced': (0.75, 4),     # ~750ms delay, good accuracy
    'high_quality': (1.0, 5),  # ~1000ms delay, best accuracy
}

# Audio Device Settings
# Set to None to auto-detect, or specify device name/index
# Examples: "CABLE Input", "Stereo Mix", None, or device index like 5
LOOPBACK_DEVICE = None  # Auto-detect CABLE Input, Stereo Mix, or default

# Device search priority (will use first found)
DEVICE_PRIORITY = [
    'CABLE Output',          # VB-Audio Virtual Cable (recommended) - captures audio
    'VB-Audio Virtual Cable',
    'Stereo Mix',            # Windows Stereo Mix
    'What U Hear',           # Creative Sound Blaster
    'Wave Out Mix',          # Realtek
    'Loopback',             # Generic loopback
]

# Classification Thresholds
MUSIC_THRESHOLD = 0.6  # probability threshold to classify as music
SPEECH_THRESHOLD = 0.3  # probability threshold to classify as speech

# Smoothing Settings
SMOOTHING_WINDOW = 3  # number of predictions to average for stability (lower = faster response)
SILENCE_DURATION_BEFORE_RESUME = 2.0  # seconds of silence before resuming

# Performance Settings
MAX_LATENCY = 0.3  # target max latency in seconds (300ms)
BUFFER_SIZE = int(SAMPLE_RATE * CHUNK_DURATION)  # samples per chunk

# YAMNet Model Settings
YAMNET_MODEL_URL = 'https://tfhub.dev/google/yamnet/1'

# YAMNet class labels that indicate music
MUSIC_CLASSES = [
    'Music',
    'Musical instrument',
    'Plucked string instrument',
    'Guitar',
    'Electric guitar',
    'Bass guitar',
    'Acoustic guitar',
    'Steel guitar, slide guitar',
    'Tapping (guitar technique)',
    'Strum',
    'Banjo',
    'Sitar',
    'Mandolin',
    'Zither',
    'Ukulele',
    'Keyboard (musical)',
    'Piano',
    'Electric piano',
    'Organ',
    'Electronic organ',
    'Hammond organ',
    'Synthesizer',
    'Sampler',
    'Harpsichord',
    'Percussion',
    'Drum kit',
    'Drum',
    'Snare drum',
    'Rimshot',
    'Drum roll',
    'Bass drum',
    'Timpani',
    'Tabla',
    'Cymbal',
    'Hi-hat',
    'Tambourine',
    'Rattle (instrument)',
    'Maraca',
    'Gong',
    'Tubular bells',
    'Mallet percussion',
    'Marimba, xylophone',
    'Glockenspiel',
    'Vibraphone',
    'Steelpan',
    'Bowed string instrument',
    'String section',
    'Violin, fiddle',
    'Pizzicato',
    'Cello',
    'Double bass',
    'Wind instrument, woodwind instrument',
    'Flute',
    'Saxophone',
    'Clarinet',
    'Brass instrument',
    'French horn',
    'Trumpet',
    'Trombone',
    'Harmonica',
    'Accordion',
]

# YAMNet class labels that indicate speech/voice
SPEECH_CLASSES = [
    'Speech',
    'Male speech, man speaking',
    'Female speech, woman speaking',
    'Child speech, kid speaking',
    'Conversation',
    'Narration, monologue',
    'Babbling',
    'Speech synthesizer',
    'Shout',
    'Bellow',
    'Whoop',
    'Yell',
    'Children shouting',
    'Screaming',
    'Whispering',
    'Laughter',
    'Baby laughter',
    'Giggle',
    'Snicker',
    'Belly laugh',
    'Chuckle, chortle',
    'Crying, sobbing',
    'Baby cry, infant cry',
    'Whimper',
    'Wail, moan',
    'Sigh',
    'Gasp',
    'Pant',
    'Snort',
    'Cough',
    'Throat clearing',
    'Sneeze',
    'Sniff',
    'Run',
    'Shuffle',
    'Walk, footsteps',
]

# Logging Settings
LOG_LEVEL = 'INFO'  # DEBUG, INFO, WARNING, ERROR
LOG_CLASSIFICATIONS = True  # log classification results in real-time

