# Usage Guide

Complete guide for using the Meeting Audio Bridge.

## Quick Start

### 1. Installation

```bash
# Clone or navigate to the project
cd meeting-audio-bridge

# Install dependencies
pip install -e .

# Install Playwright browsers
playwright install chromium

# Install GStreamer (Ubuntu/Debian)
sudo apt-get install gstreamer1.0-tools gstreamer1.0-plugins-{base,good,bad,ugly} \
    gstreamer1.0-libav python3-gi gir1.2-gst-plugins-bad-1.0

# Install PipeWire
sudo apt-get install pipewire pipewire-pulse
```

### 2. Run Simple Example

```bash
# Terminal 1: Start signaling server and join meeting
python examples/simple_receive.py "https://meet.google.com/your-meeting-code"

# Terminal 2: Listen to audio
gst-launch-1.0 pipewiresrc stream-properties="props,node.name=meeting-to-app" ! \
    audioconvert ! autoaudiosink
```

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│  Meeting (Teams/Google Meet)                                    │
│  ↕ (WebRTC audio streams)                                       │
└────────────────────────┬────────────────────────────────────────┘
                         │
┌────────────────────────┴────────────────────────────────────────┐
│  Chromium Browser (controlled by Playwright)                    │
│  • browser_bridge.js captures meeting audio                     │
│  • Creates local WebRTC connection to GStreamer                 │
└────────────────────────┬────────────────────────────────────────┘
                         │ (HTTP: SDP/ICE via localhost:9001)
┌────────────────────────┴────────────────────────────────────────┐
│  Python Components                                              │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  MeetingBot (bot.py)                                     │  │
│  │  • Joins meeting via Playwright                          │  │
│  │  • Injects browser_bridge.js                             │  │
│  │  • Forwards SDP/ICE between browser and signaling server │  │
│  └──────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  SignalingServer (signaling.py)                          │  │
│  │  • HTTP server on localhost:9001                         │  │
│  │  • Handles WebRTC negotiation                            │  │
│  │  • Controls GStreamer pipeline                           │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────────┘
                         │
┌────────────────────────┴────────────────────────────────────────┐
│  GStreamer Pipeline with webrtcbin                              │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  webrtcbin (WebRTC connection to browser)                │  │
│  │  ↓ (decode incoming audio)                               │  │
│  │  pipewiresink → meeting-to-app (output)                  │  │
│  │                                                           │  │
│  │  pipewiresrc ← app-to-meeting (input)                    │  │
│  │  ↓ (encode outgoing audio)                               │  │
│  │  webrtcbin (send to browser → meeting)                   │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────────┘
                         │ (PipeWire connections)
┌────────────────────────┴────────────────────────────────────────┐
│  Your GStreamer Application                                     │
│  • Read from: meeting-to-app                                    │
│  • Write to: app-to-meeting                                     │
└─────────────────────────────────────────────────────────────────┘
```

## Component Details

### MeetingBot (meeting_bridge/bot.py)

The bot handles joining meetings and setting up the audio bridge.

**Basic usage:**

```python
from meeting_bridge import MeetingBot

bot = MeetingBot(
    meeting_url="https://meet.google.com/abc-defg-hij",
    bot_name="MyBot",
    signaling_url="http://localhost:9001",  # default
    headless=False  # True for headless mode
)

await bot.start()
```

**Supported platforms:**
- Google Meet (`meet.google.com`)
- Microsoft Teams (`teams.microsoft.com`, `teams.live.com`)

**Platform detection:**
Automatic based on URL.

### SignalingServer (meeting_bridge/signaling.py)

The signaling server handles WebRTC negotiation.

**Basic usage:**

```python
from meeting_bridge import SignalingServer

server = SignalingServer(
    host='localhost',  # default
    port=9001          # default
)

await server.start()
```

**Custom GStreamer pipeline:**

```python
from meeting_bridge.signaling import SignalingServer, GStreamerPipeline

# Create custom pipeline
custom_pipeline = """
webrtcbin name=sendrecv
! your custom elements here
"""

pipeline = GStreamerPipeline(pipeline_string=custom_pipeline)
server = SignalingServer(pipeline=pipeline)

await server.start()
```

### Browser Bridge (meeting_bridge/browser_bridge.js)

Minimal JavaScript (80 lines) that runs in the browser to:
1. Find and capture meeting audio streams
2. Combine multiple audio sources
3. Create WebRTC peer connection
4. Send SDP/ICE to Python

**You don't need to modify this file** unless you want to customize audio capture.

## Common Use Cases

### Use Case 1: Record Meeting Audio

```bash
# Start bridge
python examples/simple_receive.py "https://meet.google.com/xxx"

# In another terminal, record to file
gst-launch-1.0 pipewiresrc stream-properties="props,node.name=meeting-to-app" ! \
    audioconvert ! wavenc ! filesink location=meeting.wav
```

### Use Case 2: Real-time Audio Processing

```python
#!/usr/bin/env python3
import gi
gi.require_version('Gst', '1.0')
from gi.repository import Gst, GLib

Gst.init(None)

pipeline = Gst.parse_launch("""
    pipewiresrc stream-properties="props,node.name=meeting-to-app"
    ! audioconvert
    ! your-custom-processing
    ! audioconvert
    ! pipewiresink stream-properties="props,node.name=app-to-meeting"
""")

pipeline.set_state(Gst.State.PLAYING)

try:
    GLib.MainLoop().run()
except KeyboardInterrupt:
    pipeline.set_state(Gst.State.NULL)
```

### Use Case 3: Voice Bot (TTS Integration)

```bash
# In your application:
# 1. Listen to meeting audio from meeting-to-app
# 2. Process with STT (speech-to-text)
# 3. Generate response
# 4. Use TTS to create audio
# 5. Send to app-to-meeting

# Example TTS pipeline:
echo "Hello from the bot" | \
    piper --model en_US-lessac-medium --output-raw | \
    gst-launch-1.0 fdsrc ! \
    audio/x-raw,rate=22050,channels=1,format=S16LE ! \
    audioconvert ! audioresample ! \
    audio/x-raw,rate=48000,channels=2 ! \
    pipewiresink stream-properties="props,node.name=app-to-meeting"
```

### Use Case 4: Monitoring and Analysis

```python
# Create a monitoring pipeline that:
# - Records raw audio
# - Generates real-time transcripts
# - Detects speaker changes
# - Analyzes sentiment

from meeting_bridge import MeetingBot, SignalingServer

# Your processing code here
```

## PipeWire Integration

The signaling server creates two PipeWire nodes:

- **meeting-to-app**: Audio FROM the meeting (receive)
- **app-to-meeting**: Audio TO the meeting (send)

### Listing PipeWire Nodes

```bash
pw-cli list-objects Node | grep -A 3 "meeting"
```

### Connecting with pw-link

```bash
# List all ports
pw-link -l

# Connect manually
pw-link meeting-to-app:output_FL your-app:input_FL
```

### Using in GStreamer

```bash
# Source (receive from meeting)
pipewiresrc stream-properties="props,node.name=meeting-to-app"

# Sink (send to meeting)
pipewiresink stream-properties="props,node.name=app-to-meeting"
```

## Testing

### Run All Tests

```bash
pytest -v
```

### Run Specific Tests

```bash
# Unit tests only
pytest tests/test_bot.py -v

# Integration tests
pytest tests/test_integration.py -v

# Skip slow tests
pytest -m "not slow"
```

### Run with Coverage

```bash
pytest --cov=meeting_bridge --cov-report=html
```

## Troubleshooting

### Issue: No audio from meeting

**Check:**
1. Browser has captured audio streams (check browser console)
2. PipeWire nodes are created: `pw-cli list-objects Node`
3. GStreamer pipeline is running: check signaling server output
4. WebRTC connection established: check for "Connection state: connected" in logs

### Issue: Bot can't join meeting

**Check:**
1. Meeting URL is correct
2. Meeting allows external participants
3. For Google Meet: Verify selectors in bot.py still match current UI
4. For Teams: Meeting link is valid and not expired

### Issue: Python can't find gi.repository

```bash
# Install PyGObject
sudo apt-get install python3-gi python3-gi-cairo gir1.2-gtk-3.0
pip install PyGObject
```

### Issue: Playwright browser not found

```bash
playwright install chromium
```

### Issue: PipeWire nodes not appearing

```bash
# Check if PipeWire is running
systemctl --user status pipewire

# Restart PipeWire
systemctl --user restart pipewire
```

## Advanced Configuration

### Custom Browser Args

```python
bot = MeetingBot(meeting_url, bot_name)

# Modify bot.py to add custom Chromium args:
# args=['--disable-gpu', '--no-sandbox', etc.]
```

### Custom Signaling Port

```python
server = SignalingServer(host='0.0.0.0', port=8080)
bot = MeetingBot(meeting_url, bot_name, signaling_url="http://localhost:8080")
```

### Headless Mode

```python
bot = MeetingBot(meeting_url, bot_name, headless=True)
```

Note: Headless mode may have issues with WebRTC. Test thoroughly.

## Examples

See `examples/` directory:
- `simple_receive.py` - Basic audio receiving
- `bidirectional.py` - Two-way audio
- `gstreamer_pipelines.md` - GStreamer pipeline examples

## API Reference

See source code documentation:
- `meeting_bridge/bot.py` - MeetingBot class
- `meeting_bridge/signaling.py` - SignalingServer and GStreamerPipeline classes
- `meeting_bridge/browser_bridge.js` - Browser-side audio capture

## Contributing

1. Write tests first (TDD approach)
2. Run tests: `pytest -v`
3. Format code: `black meeting_bridge/`
4. Check types: `mypy meeting_bridge/`
5. Submit PR

## License

MIT
