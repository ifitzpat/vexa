#!/usr/bin/env python3
"""
Bidirectional audio example

This example shows:
1. Receiving audio from the meeting
2. Processing audio with your application
3. Sending audio back to the meeting
"""
import asyncio
import sys
import subprocess
from meeting_bridge import MeetingBot, SignalingServer


async def run_signaling_server():
    """Run the signaling server"""
    server = SignalingServer(host='localhost', port=9001)
    await server.start()


async def join_meeting(meeting_url: str, bot_name: str = "AudioBot"):
    """Join the meeting"""
    bot = MeetingBot(
        meeting_url=meeting_url,
        bot_name=bot_name,
        signaling_url="http://localhost:9001",
        headless=False
    )

    await bot.start()


def start_audio_processor():
    """
    Start a simple audio processor using GStreamer
    This reads from meeting-to-app and writes to app-to-meeting
    """
    pipeline = """
    pipewiresrc stream-properties="props,node.name=meeting-to-app"
    ! audioconvert
    ! audioresample
    ! audio/x-raw,rate=48000,channels=2
    ! tee name=t

    t. ! queue ! autoaudiosink

    t. ! queue
    ! audioconvert
    ! pipewiresink stream-properties="props,node.name=app-to-meeting"
    """

    print("🎵 Starting audio processor (passthrough mode)...")
    print("   This will:")
    print("   - Receive audio from meeting")
    print("   - Play it to your speakers")
    print("   - Send it back to the meeting (echo)")
    print()

    # Start GStreamer in background
    proc = subprocess.Popen(
        ['gst-launch-1.0'] + pipeline.split(),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    return proc


async def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: python bidirectional.py <meeting_url>")
        print()
        print("Examples:")
        print("  python bidirectional.py https://meet.google.com/abc-defg-hij")
        sys.exit(1)

    meeting_url = sys.argv[1]

    print("=" * 60)
    print("Meeting Audio Bridge - Bidirectional Example")
    print("=" * 60)
    print()
    print("This example demonstrates two-way audio:")
    print("  📥 Receive audio from meeting participants")
    print("  🔄 Process audio (currently just passthrough)")
    print("  📤 Send audio back to the meeting")
    print()
    print("NOTE: This creates an echo! For real use, you'd process")
    print("      the audio or use a different source.")
    print()
    print("=" * 60)
    print()

    # Start audio processor
    audio_proc = start_audio_processor()

    # Wait a moment for processor to initialize
    await asyncio.sleep(2)

    # Run server and bot
    try:
        await asyncio.gather(
            run_signaling_server(),
            join_meeting(meeting_url)
        )
    except KeyboardInterrupt:
        print("\n👋 Stopping audio processor...")
        audio_proc.terminate()
        print("Goodbye!")


if __name__ == '__main__':
    asyncio.run(main())
