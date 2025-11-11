# GStreamer Pipeline Examples

This document shows various GStreamer pipelines you can use with the Meeting Audio Bridge.

## Prerequisites

The signaling server creates two PipeWire nodes:
- **meeting-to-app**: Audio output from the meeting
- **app-to-meeting**: Audio input to send to the meeting

## Basic Examples

### 1. Save Meeting Audio to File

```bash
gst-launch-1.0 \
  pipewiresrc stream-properties="props,node.name=meeting-to-app" ! \
  audioconvert ! \
  wavenc ! \
  filesink location=meeting.wav
```

### 2. Play Meeting Audio to Speakers

```bash
gst-launch-1.0 \
  pipewiresrc stream-properties="props,node.name=meeting-to-app" ! \
  audioconvert ! \
  autoaudiosink
```

### 3. Send Audio File to Meeting

```bash
gst-launch-1.0 \
  filesrc location=myaudio.wav ! \
  wavparse ! \
  audioconvert ! \
  audioresample ! \
  audio/x-raw,rate=48000,channels=2 ! \
  pipewiresink stream-properties="props,node.name=app-to-meeting"
```

### 4. Send Microphone to Meeting

```bash
gst-launch-1.0 \
  pulsesrc ! \
  audioconvert ! \
  audioresample ! \
  audio/x-raw,rate=48000,channels=2 ! \
  pipewiresink stream-properties="props,node.name=app-to-meeting"
```

## Advanced Examples

### 5. Record Meeting and Monitor

```bash
gst-launch-1.0 \
  pipewiresrc stream-properties="props,node.name=meeting-to-app" ! \
  audioconvert ! \
  tee name=t \
  \
  t. ! queue ! autoaudiosink \
  t. ! queue ! wavenc ! filesink location=recording.wav
```

### 6. Voice Processing (Pitch Shift)

```bash
gst-launch-1.0 \
  pipewiresrc stream-properties="props,node.name=meeting-to-app" ! \
  audioconvert ! \
  pitch pitch=1.5 ! \
  audioconvert ! \
  pipewiresink stream-properties="props,node.name=app-to-meeting"
```

### 7. Audio Effects Chain

```bash
gst-launch-1.0 \
  pipewiresrc stream-properties="props,node.name=meeting-to-app" ! \
  audioconvert ! \
  audioecho delay=50000000 intensity=0.6 feedback=0.4 ! \
  audiodynamic mode=compressor threshold=0.5 ratio=0.5 ! \
  audioconvert ! \
  pipewiresink stream-properties="props,node.name=app-to-meeting"
```

### 8. Real-time Transcription (with Whisper)

```bash
# This is a conceptual example - you'd need to implement the Whisper element
gst-launch-1.0 \
  pipewiresrc stream-properties="props,node.name=meeting-to-app" ! \
  audioconvert ! \
  audioresample ! \
  audio/x-raw,rate=16000,channels=1 ! \
  filesink location=/dev/stdout | \
  python whisper_transcribe.py
```

### 9. Bidirectional with Mixing

```bash
gst-launch-1.0 \
  audiomixer name=mix ! \
  audioconvert ! \
  pipewiresink stream-properties="props,node.name=app-to-meeting" \
  \
  pipewiresrc stream-properties="props,node.name=meeting-to-app" ! \
  audioconvert ! \
  mix. \
  \
  pulsesrc ! \
  audioconvert ! \
  audioresample ! \
  audio/x-raw,rate=48000,channels=2 ! \
  mix.
```

### 10. Stream to RTMP (Broadcast Meeting)

```bash
gst-launch-1.0 \
  pipewiresrc stream-properties="props,node.name=meeting-to-app" ! \
  audioconvert ! \
  audioresample ! \
  voaacenc bitrate=128000 ! \
  mux. \
  \
  videotestsrc pattern=black ! \
  video/x-raw,width=1280,height=720,framerate=30/1 ! \
  x264enc bitrate=2500 ! \
  h264parse ! \
  mux. \
  \
  flvmux name=mux ! \
  rtmpsink location='rtmp://your-server/live/stream_key'
```

## Python GStreamer Integration

### Using GStreamer Python Bindings

```python
import gi
gi.require_version('Gst', '1.0')
from gi.repository import Gst, GLib

Gst.init(None)

# Create pipeline
pipeline = Gst.parse_launch("""
    pipewiresrc stream-properties="props,node.name=meeting-to-app"
    ! audioconvert
    ! audioresample
    ! audio/x-raw,rate=48000,channels=2
    ! autoaudiosink
""")

# Start pipeline
pipeline.set_state(Gst.State.PLAYING)

# Run main loop
loop = GLib.MainLoop()
try:
    loop.run()
except KeyboardInterrupt:
    pass

# Cleanup
pipeline.set_state(Gst.State.NULL)
```

### Your Custom Audio Processing

```python
#!/usr/bin/env python3
"""
Custom audio processor that works with the meeting bridge
"""
import gi
gi.require_version('Gst', '1.0')
from gi.repository import Gst, GLib
import numpy as np

Gst.init(None)

class MeetingAudioProcessor:
    def __init__(self):
        self.pipeline = self.create_pipeline()

    def create_pipeline(self):
        """Create GStreamer pipeline with your processing"""
        pipeline_str = """
        pipewiresrc stream-properties="props,node.name=meeting-to-app" name=src
        ! audioconvert
        ! audioresample
        ! audio/x-raw,rate=48000,channels=2,format=F32LE
        ! appsink name=sink emit-signals=true

        appsrc name=appsrc
        ! audioconvert
        ! audioresample
        ! audio/x-raw,rate=48000,channels=2
        ! pipewiresink stream-properties="props,node.name=app-to-meeting"
        """

        pipeline = Gst.parse_launch(pipeline_str)

        # Get appsink and connect callback
        sink = pipeline.get_by_name('sink')
        sink.connect('new-sample', self.on_new_sample)

        # Get appsrc for sending processed audio
        self.appsrc = pipeline.get_by_name('appsrc')

        return pipeline

    def on_new_sample(self, sink):
        """Process audio samples"""
        sample = sink.emit('pull-sample')
        buffer = sample.get_buffer()

        # Get audio data as numpy array
        success, map_info = buffer.map(Gst.MapFlags.READ)
        if not success:
            return Gst.FlowReturn.ERROR

        # Convert to numpy
        audio_data = np.frombuffer(map_info.data, dtype=np.float32)

        # YOUR PROCESSING HERE
        # Example: Simple volume adjustment
        processed = audio_data * 0.8

        # Send processed audio back
        out_buffer = Gst.Buffer.new_wrapped(processed.tobytes())
        self.appsrc.emit('push-buffer', out_buffer)

        buffer.unmap(map_info)
        return Gst.FlowReturn.OK

    def start(self):
        """Start processing"""
        self.pipeline.set_state(Gst.State.PLAYING)
        loop = GLib.MainLoop()
        try:
            loop.run()
        except KeyboardInterrupt:
            pass
        finally:
            self.pipeline.set_state(Gst.State.NULL)

if __name__ == '__main__':
    processor = MeetingAudioProcessor()
    processor.start()
```

## Debugging

### List PipeWire Nodes

```bash
pw-cli list-objects Node | grep -A 5 "meeting"
```

### Monitor PipeWire Connections

```bash
pw-top
```

### Test Audio Flow

```bash
# Generate test tone and send to meeting
gst-launch-1.0 \
  audiotestsrc freq=440 ! \
  audioconvert ! \
  pipewiresink stream-properties="props,node.name=app-to-meeting"
```

### Check GStreamer Capabilities

```bash
gst-inspect-1.0 pipewiresrc
gst-inspect-1.0 pipewiresink
```
