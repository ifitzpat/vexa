"""
MeetingBot - Playwright-based bot for joining Teams and Google Meet
"""
import asyncio
import os
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional
from playwright.async_api import async_playwright, Page, Browser
import aiohttp


class Platform(Enum):
    """Supported meeting platforms"""
    GOOGLE_MEET = "google_meet"
    TEAMS = "teams"


@dataclass
class BotConfig:
    """Configuration for meeting bot"""
    meeting_url: str
    bot_name: str
    platform: Platform
    signaling_url: str = "http://localhost:9001"
    headless: bool = False


class MeetingBot:
    """
    Bot that joins Teams/Google Meet and provides two-way audio access
    """

    def __init__(
        self,
        meeting_url: str,
        bot_name: str,
        signaling_url: str = "http://localhost:9001",
        headless: bool = False
    ):
        """
        Initialize meeting bot

        Args:
            meeting_url: URL of the meeting to join
            bot_name: Display name for the bot
            signaling_url: URL of the WebRTC signaling server
            headless: Run browser in headless mode
        """
        self.meeting_url = meeting_url
        self.bot_name = bot_name
        self.signaling_url = signaling_url
        self.headless = headless
        self.platform = self._detect_platform(meeting_url)
        self.page: Optional[Page] = None
        self.browser: Optional[Browser] = None

        # Path to browser bridge JavaScript
        self.bridge_js_path = os.path.join(
            os.path.dirname(__file__),
            'browser_bridge.js'
        )

    def _detect_platform(self, url: str) -> Platform:
        """
        Detect platform from meeting URL

        Args:
            url: Meeting URL

        Returns:
            Platform enum

        Raises:
            ValueError: If URL is not recognized
        """
        url_lower = url.lower()

        if 'meet.google.com' in url_lower:
            return Platform.GOOGLE_MEET
        elif 'teams.microsoft.com' in url_lower or 'teams.live.com' in url_lower:
            return Platform.TEAMS
        else:
            raise ValueError(f"Unsupported meeting URL: {url}")

    async def start(self):
        """
        Start the bot - join meeting and setup audio bridge
        """
        async with async_playwright() as p:
            # Setup browser
            self.browser = await p.chromium.launch(
                headless=self.headless,
                args=[
                    '--use-fake-ui-for-media-stream',  # Auto-accept mic/camera
                    '--disable-web-security',  # For local WebRTC
                    '--autoplay-policy=no-user-gesture-required',
                ]
            )

            self.page = await self.browser.new_page()

            # Join meeting based on platform
            if self.platform == Platform.GOOGLE_MEET:
                await self._join_google_meet(self.page)
            elif self.platform == Platform.TEAMS:
                await self._join_teams(self.page)

            # Setup audio bridge
            await self._setup_audio_bridge(self.page)

            print(f"✅ Bot '{self.bot_name}' joined meeting successfully")
            print("🎵 Audio bridge active - listening for audio...")

            # Keep running
            try:
                await asyncio.Future()  # Run forever
            except KeyboardInterrupt:
                print("\n👋 Shutting down bot...")
            finally:
                if self.browser:
                    await self.browser.close()

    async def _setup_browser(self) -> Page:
        """
        Setup browser instance (for testing)

        Returns:
            Page object
        """
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            page = await browser.new_page()
            return page

    async def _join_google_meet(self, page: Page):
        """
        Join a Google Meet meeting

        Args:
            page: Playwright page object
        """
        print(f"🔗 Navigating to Google Meet: {self.meeting_url}")
        await page.goto(self.meeting_url, wait_until='networkidle')

        # Wait for page to settle
        await page.wait_for_timeout(3000)

        # Enter name
        print(f"📝 Entering name: {self.bot_name}")
        try:
            name_selector = 'input[placeholder*="name" i], input[aria-label*="name" i]'
            await page.wait_for_selector(name_selector, timeout=10000)
            await page.fill(name_selector, self.bot_name)
        except Exception as e:
            print(f"⚠️ Could not find name input: {e}")

        # Try to mute mic (it's usually muted by default)
        try:
            # Look for mic button - various selectors
            mic_selectors = [
                'button[aria-label*="microphone" i]',
                'button[aria-label*="mic" i]',
                'div[data-is-muted="false"]',
            ]
            for selector in mic_selectors:
                try:
                    await page.click(selector, timeout=1000)
                    print("🎤 Muted microphone")
                    break
                except:
                    continue
        except Exception as e:
            print(f"ℹ️ Microphone control not found or already muted")

        # Try to turn off camera
        try:
            camera_selectors = [
                'button[aria-label*="camera" i]',
                'button[aria-label*="video" i]',
            ]
            for selector in camera_selectors:
                try:
                    await page.click(selector, timeout=1000)
                    print("📹 Turned off camera")
                    break
                except:
                    continue
        except Exception as e:
            print(f"ℹ️ Camera control not found or already off")

        # Click "Ask to join" button
        print("🚪 Clicking 'Ask to join'...")
        try:
            join_selectors = [
                'button:has-text("Ask to join")',
                'button:has-text("Join")',
                'button[aria-label*="Ask to join" i]',
            ]
            for selector in join_selectors:
                try:
                    await page.click(selector, timeout=2000)
                    print("✅ Clicked join button")
                    break
                except:
                    continue
        except Exception as e:
            print(f"⚠️ Could not click join button: {e}")

        # Wait for admission (video/audio elements appear when admitted)
        print("⏳ Waiting for admission to meeting...")
        try:
            await page.wait_for_selector('video, audio', timeout=60000)
            print("✅ Admitted to meeting!")
        except Exception as e:
            print(f"⚠️ Timeout waiting for admission: {e}")
            # Continue anyway, might already be in

    async def _join_teams(self, page: Page):
        """
        Join a Microsoft Teams meeting

        Args:
            page: Playwright page object
        """
        print(f"🔗 Navigating to Teams: {self.meeting_url}")
        await page.goto(self.meeting_url, wait_until='networkidle', timeout=30000)
        await page.wait_for_timeout(1000)

        # Click continue button if present
        print("🔍 Looking for continue button...")
        try:
            continue_btn = page.locator('button:has-text("Continue on this browser")').first()
            await continue_btn.wait_for(timeout=5000)
            await continue_btn.click()
            print("✅ Clicked continue button")
            await page.wait_for_timeout(500)
        except Exception as e:
            print("ℹ️ Continue button not found, proceeding...")

        # Turn off camera
        print("📹 Attempting to turn off camera...")
        try:
            camera_btn = page.locator('button[data-tid="toggle-video"]').first()
            await camera_btn.wait_for(timeout=3000)
            await camera_btn.click()
            print("✅ Camera turned off")
        except Exception as e:
            print("ℹ️ Camera button not found or already off")

        # Set display name
        print(f"📝 Setting display name to: {self.bot_name}")
        try:
            name_input = page.locator('input[type="text"][placeholder*="name" i]').first()
            await name_input.wait_for(timeout=3000)
            await name_input.fill(self.bot_name)
            print("✅ Display name set")
        except Exception as e:
            print(f"ℹ️ Display name input not found: {e}")

        # Click join now button
        print("🚪 Clicking 'Join now'...")
        try:
            join_btn = page.locator('button:has-text("Join now"), button[data-tid="prejoin-join-button"]').first()
            await join_btn.wait_for(timeout=5000)
            await join_btn.click()
            print("✅ Clicked join button")
            await page.wait_for_timeout(2000)
        except Exception as e:
            print(f"⚠️ Could not click join button: {e}")

        print("✅ Joined Teams meeting")

    async def _setup_audio_bridge(self, page: Page):
        """
        Setup audio bridge - inject JavaScript and expose handlers

        Args:
            page: Playwright page object
        """
        print("🔧 Setting up audio bridge...")

        # Read browser bridge JavaScript
        with open(self.bridge_js_path, 'r') as f:
            bridge_js = f.read()

        # Expose Python functions to browser
        await page.expose_function('sendSDPOffer', self._handle_sdp_from_browser)
        await page.expose_function('sendICECandidate', self._handle_ice_from_browser)

        # Inject JavaScript into page
        await page.evaluate(bridge_js)

        print("✅ Audio bridge setup complete")

    async def _handle_sdp_from_browser(self, sdp_data: dict):
        """
        Handle SDP offer from browser, forward to signaling server

        Args:
            sdp_data: Dictionary with 'type' and 'sdp' keys
        """
        print(f"📨 Received SDP {sdp_data['type']} from browser")

        # Forward to signaling server
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.signaling_url}/browser-offer",
                json=sdp_data
            ) as resp:
                answer = await resp.json()
                print(f"📨 Received SDP answer from signaling server")

                # Send answer back to browser
                await self.page.evaluate(
                    f"window.handleSDPAnswer({answer})"
                )

    async def _handle_ice_from_browser(self, candidate: dict):
        """
        Handle ICE candidate from browser, forward to signaling server

        Args:
            candidate: Dictionary with ICE candidate data
        """
        print(f"🧊 Forwarding ICE candidate to signaling server")

        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.signaling_url}/browser-ice",
                json=candidate
            ) as resp:
                await resp.text()
