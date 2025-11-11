# Meeting Audio Bridge

Python-based two-way audio access for Teams and Google Meet using Playwright and GStreamer.

## Features

- Join Google Meet and Microsoft Teams meetings programmatically
- Capture audio from all meeting participants
- Send audio back to the meeting
- Integration with GStreamer pipelines via PipeWire
- Minimal JavaScript (browser-side audio capture only)
- Pure Python control and signaling

## Architecture

```
Meeting (Teams/Meet)
    ↕ (audio)
Browser (Playwright)
    ↕ (SDP/ICE via HTTP)
Python Signaling Server
    ↕ (GStreamer controls)
GStreamer webrtcbin
    ↕ (PipeWire)
Your Audio Application
```

## Installation

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Install GStreamer (Ubuntu/Debian)
sudo apt-get install gstreamer1.0-tools gstreamer1.0-plugins-base \
    gstreamer1.0-plugins-good gstreamer1.0-plugins-bad \
    gstreamer1.0-plugins-ugly gstreamer1.0-libav \
    python3-gi gir1.2-gst-plugins-bad-1.0

# Install PipeWire
sudo apt-get install pipewire pipewire-pulse
```

## Usage

See `examples/` directory for complete examples.

## Development

```bash
# Run tests
pytest -v

# Run tests with coverage
pytest --cov=meeting_bridge --cov-report=html

# Run specific test
pytest tests/test_meeting_bot.py::test_join_google_meet -v
```

## Project Structure

```
meeting-audio-bridge/
├── meeting_bridge/           # Main package
│   ├── __init__.py
│   ├── bot.py               # Playwright meeting bot
│   ├── signaling.py         # WebRTC signaling server
│   ├── gstreamer.py         # GStreamer integration
│   └── browser_bridge.js    # Minimal browser-side code
├── tests/                   # Pytest tests
│   ├── test_bot.py
│   ├── test_signaling.py
│   └── test_integration.py
├── examples/                # Usage examples
│   ├── simple_receive.py
│   └── bidirectional.py
├── requirements.txt
├── setup.py
└── README.md
```

## License

MIT
