#!/usr/bin/env python3
"""
Simple example: Receive audio from a meeting and save to file

This example shows:
1. Starting the signaling server
2. Joining a meeting with the bot
3. Receiving audio via GStreamer
4. Saving audio to a file
"""
import asyncio
import sys
from meeting_bridge import MeetingBot, SignalingServer


async def run_signaling_server():
    """Run the signaling server in the background"""
    server = SignalingServer(host='localhost', port=9001)
    await server.start()


async def join_meeting(meeting_url: str, bot_name: str = "AudioBot"):
    """Join the meeting"""
    bot = MeetingBot(
        meeting_url=meeting_url,
        bot_name=bot_name,
        signaling_url="http://localhost:9001",
        headless=False  # Set to True for headless mode
    )

    await bot.start()


async def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: python simple_receive.py <meeting_url>")
        print()
        print("Examples:")
        print("  python simple_receive.py https://meet.google.com/abc-defg-hij")
        print("  python simple_receive.py https://teams.microsoft.com/l/meetup-join/...")
        sys.exit(1)

    meeting_url = sys.argv[1]

    print("=" * 60)
    print("Meeting Audio Bridge - Simple Receive Example")
    print("=" * 60)
    print()
    print("This example will:")
    print("  1. Start a WebRTC signaling server")
    print("  2. Join the meeting with a bot")
    print("  3. Capture audio from the meeting")
    print("  4. Output audio to PipeWire (meeting-to-app)")
    print()
    print("You can then connect your app to the PipeWire output:")
    print("  gst-launch-1.0 pipewiresrc stream-properties=\"props,node.name=meeting-to-app\" ! \\")
    print("    audioconvert ! wavenc ! filesink location=meeting.wav")
    print()
    print("=" * 60)
    print()

    # Run both server and bot concurrently
    try:
        await asyncio.gather(
            run_signaling_server(),
            join_meeting(meeting_url)
        )
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")


if __name__ == '__main__':
    asyncio.run(main())
