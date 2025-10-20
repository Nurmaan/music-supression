# Latency Optimization Guide

## The Delay Problem

When watching videos, audio delay makes the experience terrible. The app processes audio in chunks, and each chunk adds latency.

## Understanding Latency

**Total Delay = Chunk Duration + Processing Time + Buffer Delays**

Example with 1-second chunks:
```
Video plays → Audio captured → 1s wait → Classify → Output
                                ↑
                         YOU EXPERIENCE THIS DELAY
```

This makes dialogue feel "off" and ruins the viewing experience.

## Latency Modes (Now in GUI!)

The GUI now has **4 latency modes** to choose from:

### 🏃 Ultra Low Latency (250ms)
- **Best for:** Live videos, gaming, real-time communication
- **Delay:** ~250ms (quarter second)
- **Chunk size:** 0.25 seconds
- **Accuracy:** Lower - may miss short music segments
- **Recommended:** When delay is more important than perfect detection

### ⚡ Low Latency (500ms) ⭐ RECOMMENDED
- **Best for:** YouTube videos, movies, general use
- **Delay:** ~500ms (half second)
- **Chunk size:** 0.5 seconds
- **Accuracy:** Good - balanced performance
- **Recommended:** **DEFAULT for watching videos**

### ⚖️ Balanced (750ms)
- **Best for:** Podcasts, audiobooks
- **Delay:** ~750ms (3/4 second)
- **Chunk size:** 0.75 seconds
- **Accuracy:** Very good
- **Recommended:** When you want better accuracy but can tolerate some delay

### 🎯 High Quality (1000ms)
- **Best for:** Music analysis, background filtering
- **Delay:** ~1000ms (1 full second)
- **Chunk size:** 1.0 seconds
- **Accuracy:** Best - most reliable classification
- **Recommended:** When accuracy is critical and delay doesn't matter

## Quick Comparison

| Mode | Delay | Accuracy | Best For | Video Watching |
|------|-------|----------|----------|----------------|
| Ultra Low | 250ms | ⭐⭐ | Gaming, live streams | ✓✓✓ Excellent |
| **Low** | **500ms** | **⭐⭐⭐** | **Videos, movies** | **✓✓✓ Perfect** ⭐ |
| Balanced | 750ms | ⭐⭐⭐⭐ | Podcasts | ✓✓ Good |
| High Quality | 1000ms | ⭐⭐⭐⭐⭐ | Background filtering | ✓ Noticeable |

## How to Change Latency Mode

### In the GUI:

1. Look for **"Latency Mode"** section
2. Select your preferred mode:
   - ( ) Ultra Low (250ms) - Fast, less accurate
   - (•) **Low (500ms) - Recommended for videos** ← Select this!
   - ( ) Balanced (750ms) - Good accuracy
   - ( ) High Quality (1s) - Best accuracy

3. If filtering is running, **stop and restart** for changes to take effect

### Settings are Auto-Saved!
Your latency preference is saved when you close the GUI.

## Technical Details

Each mode changes two parameters:

| Mode | Chunk Duration | Smoothing Window | Total Delay |
|------|---------------|------------------|-------------|
| Ultra Low | 0.25s | 2 frames | ~250-300ms |
| Low | 0.5s | 3 frames | ~500-600ms |
| Balanced | 0.75s | 4 frames | ~750-850ms |
| High Quality | 1.0s | 5 frames | ~1000-1100ms |

**Chunk Duration:** How much audio to analyze at once
**Smoothing Window:** How many predictions to average (prevents flickering)

## Trade-offs

### Smaller Chunks (Lower Latency)
✓ Less delay - better for videos
✓ Faster response to changes
✗ Less accurate - might miss short music segments
✗ More CPU usage (processing more frequently)

### Larger Chunks (Higher Latency)
✓ More accurate - better music detection
✓ Less CPU usage
✗ More delay - worse for videos
✗ Slower to respond to audio changes

## Recommendations by Use Case

### 🎬 Watching YouTube Videos
**Use:** Low Latency (500ms)
- Minimal noticeable delay
- Good enough accuracy for background music
- Perfect for dialogue sync

### 🎮 Gaming / Streaming
**Use:** Ultra Low Latency (250ms)
- Fastest response
- Critical for real-time gameplay
- Acceptable accuracy loss

### 🎧 Podcasts / Audiobooks
**Use:** Balanced (750ms)
- Delay less noticeable (no video sync)
- Better accuracy for music intros/outros

### 🎵 Background Music Filtering
**Use:** High Quality (1000ms)
- You're not actively watching
- Best classification accuracy
- Delay doesn't matter

### 📺 Movies / TV Shows
**Use:** Low Latency (500ms)
- Good balance for cinematic audio
- Catches background music
- Minimal dialogue delay

## Troubleshooting

### Still Too Much Delay
1. Try **Ultra Low Latency** mode
2. Close other CPU-intensive apps
3. Use faster output device (WASAPI preferred)
4. Check your system isn't under heavy load

### Missing Short Music Segments
1. Try **Balanced** or **High Quality** mode
2. Lower the music threshold (makes detection more sensitive)
3. Increase smoothing (but adds latency)

### Audio Stuttering
1. Use **higher latency mode** (gives more buffer time)
2. Close background apps
3. Check CPU usage in Task Manager

### Classifications Flickering
1. Don't use Ultra Low mode (too little smoothing)
2. Use Low or Balanced mode
3. Can manually edit config.py to increase SMOOTHING_WINDOW

## Advanced: Manual Configuration

For power users, edit `config.py`:

```python
# Custom latency (not using presets)
CHUNK_DURATION = 0.4  # seconds (0.1 to 2.0)
SMOOTHING_WINDOW = 3  # frames (1 to 10)
BUFFER_SIZE = int(SAMPLE_RATE * CHUNK_DURATION)
```

Restart the app after editing.

## Performance Tips

### Minimize Total Latency:
1. **Use Low or Ultra Low mode** ✓
2. **Select WASAPI devices** (lowest latency API)
3. **Close background apps** (reduces processing time)
4. **Use wired headphones** (Bluetooth adds 100-200ms!)
5. **Disable Windows audio enhancements** (adds processing delay)

### Optimize for Videos:
```
Latency Mode: Low (500ms)
Music Threshold: 0.5-0.6
Speech Threshold: 0.3
Result: Minimal delay, catches background music
```

## Frequently Asked Questions

**Q: Can I get zero latency?**
A: No. The app needs time to analyze audio. Minimum ~100ms for capture/playback + chunk duration.

**Q: Why not always use Ultra Low?**
A: Accuracy suffers with very small chunks. Music might slip through.

**Q: Does latency mode affect CPU usage?**
A: Yes! Lower latency = more frequent processing = higher CPU usage.

**Q: Can I change mode while filtering?**
A: Yes, but you need to stop and restart filtering for it to take effect.

**Q: Which mode uses least battery (laptop)?**
A: High Quality mode (processes less frequently).

**Q: Best mode for Zoom/Teams calls?**
A: Ultra Low or Low - minimize delay for real-time communication.

## Measuring Your Actual Latency

Want to test your actual delay?

1. Play a video with visible rhythm (drummer, music video)
2. Watch for visual beat
3. Listen for audio beat
4. Count the delay

**Target:** <500ms for comfortable video watching

---

**TL;DR for Video Watching:** 
Select **"Low (500ms) - Recommended for videos"** in the GUI and enjoy synchronized audio! 🎬🔊

