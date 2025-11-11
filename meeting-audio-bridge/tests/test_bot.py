"""
Unit tests for MeetingBot
Following TDD: Write tests first, then implement
"""
import pytest
from unittest.mock import AsyncMock, Mock, patch, call
from meeting_bridge.bot import MeetingBot, Platform, BotConfig


class TestMeetingBotInit:
    """Test MeetingBot initialization"""

    def test_create_bot_with_google_meet_url(self, google_meet_url):
        """Test bot creation with Google Meet URL"""
        bot = MeetingBot(
            meeting_url=google_meet_url,
            bot_name="TestBot"
        )

        assert bot.meeting_url == google_meet_url
        assert bot.bot_name == "TestBot"
        assert bot.platform == Platform.GOOGLE_MEET
        assert bot.signaling_url == "http://localhost:9001"  # default

    def test_create_bot_with_teams_url(self, teams_url):
        """Test bot creation with Teams URL"""
        bot = MeetingBot(
            meeting_url=teams_url,
            bot_name="TeamBot"
        )

        assert bot.meeting_url == teams_url
        assert bot.bot_name == "TeamBot"
        assert bot.platform == Platform.TEAMS

    def test_create_bot_with_custom_signaling_url(self, google_meet_url):
        """Test bot with custom signaling server URL"""
        custom_url = "http://custom-server:8080"
        bot = MeetingBot(
            meeting_url=google_meet_url,
            bot_name="TestBot",
            signaling_url=custom_url
        )

        assert bot.signaling_url == custom_url

    def test_detect_platform_from_url(self, google_meet_url, teams_url):
        """Test automatic platform detection from URL"""
        google_bot = MeetingBot(google_meet_url, "Bot")
        assert google_bot.platform == Platform.GOOGLE_MEET

        teams_bot = MeetingBot(teams_url, "Bot")
        assert teams_bot.platform == Platform.TEAMS

    def test_invalid_meeting_url_raises_error(self):
        """Test that invalid URL raises ValueError"""
        with pytest.raises(ValueError, match="Unsupported meeting URL"):
            MeetingBot("https://zoom.us/j/123456", "Bot")


class TestGoogleMeetJoin:
    """Test Google Meet joining functionality"""

    @pytest.mark.asyncio
    async def test_join_google_meet_basic_flow(self, mock_playwright, google_meet_url):
        """Test basic Google Meet join flow"""
        bot = MeetingBot(google_meet_url, "TestBot")

        with patch('meeting_bridge.bot.async_playwright', return_value=mock_playwright['playwright']):
            # Mock the join process to complete quickly
            async def mock_join(*args, **kwargs):
                return True

            bot._join_google_meet = mock_join

            # Start join (would normally run forever, so we'll test the join part separately)
            page = await bot._setup_browser()

            # Verify browser was launched
            mock_playwright['playwright'].chromium.launch.assert_called_once()

    @pytest.mark.asyncio
    async def test_google_meet_navigate_to_url(self, mock_playwright, google_meet_url):
        """Test navigation to Google Meet URL"""
        bot = MeetingBot(google_meet_url, "TestBot")
        page = mock_playwright['page']

        await bot._join_google_meet(page)

        # Should navigate to meeting URL
        page.goto.assert_called_with(google_meet_url, wait_until='networkidle')

    @pytest.mark.asyncio
    async def test_google_meet_enter_name(self, mock_playwright, google_meet_url):
        """Test entering bot name in Google Meet"""
        bot = MeetingBot(google_meet_url, "TestBot")
        page = mock_playwright['page']

        await bot._join_google_meet(page)

        # Should fill in the name field
        calls = page.fill.call_args_list
        assert any('TestBot' in str(call) for call in calls)

    @pytest.mark.asyncio
    async def test_google_meet_mute_mic_and_camera(self, mock_playwright, google_meet_url):
        """Test that mic and camera are muted before joining"""
        bot = MeetingBot(google_meet_url, "TestBot")
        page = mock_playwright['page']

        await bot._join_google_meet(page)

        # Should attempt to mute mic and camera
        # (actual selectors will be tested in implementation)
        assert page.click.call_count >= 1  # At least click "Ask to join"

    @pytest.mark.asyncio
    async def test_google_meet_click_join_button(self, mock_playwright, google_meet_url):
        """Test clicking the join button"""
        bot = MeetingBot(google_meet_url, "TestBot")
        page = mock_playwright['page']

        await bot._join_google_meet(page)

        # Should click join button
        assert page.click.called

    @pytest.mark.asyncio
    async def test_google_meet_wait_for_admission(self, mock_playwright, google_meet_url):
        """Test waiting for admission to meeting"""
        bot = MeetingBot(google_meet_url, "TestBot")
        page = mock_playwright['page']

        # Mock admission wait
        page.wait_for_selector = AsyncMock()

        await bot._join_google_meet(page)

        # Should wait for admission (video/audio elements appear)
        page.wait_for_selector.assert_called()


class TestTeamsJoin:
    """Test Microsoft Teams joining functionality"""

    @pytest.mark.asyncio
    async def test_join_teams_basic_flow(self, mock_playwright, teams_url):
        """Test basic Teams join flow"""
        bot = MeetingBot(teams_url, "TeamBot")
        page = mock_playwright['page']

        await bot._join_teams(page)

        # Should navigate to Teams URL
        page.goto.assert_called_with(teams_url, wait_until='networkidle', timeout=30000)

    @pytest.mark.asyncio
    async def test_teams_click_continue_button(self, mock_playwright, teams_url):
        """Test clicking continue button in Teams"""
        bot = MeetingBot(teams_url, "TeamBot")
        page = mock_playwright['page']

        # Mock locator for continue button
        mock_locator = AsyncMock()
        page.locator = Mock(return_value=mock_locator)

        await bot._join_teams(page)

        # Should look for and click continue button
        assert page.locator.called

    @pytest.mark.asyncio
    async def test_teams_turn_off_camera(self, mock_playwright, teams_url):
        """Test turning off camera in Teams"""
        bot = MeetingBot(teams_url, "TeamBot")
        page = mock_playwright['page']

        mock_locator = AsyncMock()
        page.locator = Mock(return_value=mock_locator)

        await bot._join_teams(page)

        # Should attempt to turn off camera
        page.locator.assert_called()

    @pytest.mark.asyncio
    async def test_teams_set_display_name(self, mock_playwright, teams_url):
        """Test setting display name in Teams"""
        bot = MeetingBot(teams_url, "TeamBot")
        page = mock_playwright['page']

        mock_locator = AsyncMock()
        page.locator = Mock(return_value=mock_locator)

        await bot._join_teams(page)

        # Should fill in display name
        # (actual implementation will use locator.fill)


class TestAudioBridge:
    """Test audio bridge setup"""

    @pytest.mark.asyncio
    async def test_setup_audio_bridge_injects_javascript(self, mock_playwright, google_meet_url):
        """Test that audio bridge JavaScript is injected into page"""
        bot = MeetingBot(google_meet_url, "TestBot")
        page = mock_playwright['page']

        await bot._setup_audio_bridge(page)

        # Should evaluate JavaScript code
        page.evaluate.assert_called_once()
        # JavaScript code should contain audio capture logic
        js_code = page.evaluate.call_args[0][0]
        assert 'audioContext' in js_code or 'MediaStream' in js_code

    @pytest.mark.asyncio
    async def test_setup_audio_bridge_exposes_sdp_handler(self, mock_playwright, google_meet_url):
        """Test that SDP handler is exposed to browser"""
        bot = MeetingBot(google_meet_url, "TestBot")
        page = mock_playwright['page']

        await bot._setup_audio_bridge(page)

        # Should expose Python function to browser
        page.expose_function.assert_called()
        # Check if sendSDPOffer was exposed
        calls = [call[0][0] for call in page.expose_function.call_args_list]
        assert 'sendSDPOffer' in calls

    @pytest.mark.asyncio
    async def test_handle_sdp_from_browser(self, mock_playwright, google_meet_url, mock_aiohttp_session):
        """Test handling SDP offer from browser"""
        bot = MeetingBot(google_meet_url, "TestBot")

        sdp_data = {
            'type': 'offer',
            'sdp': 'v=0\r\no=- 123 456 IN IP4 127.0.0.1\r\n...'
        }

        with patch('aiohttp.ClientSession', return_value=mock_aiohttp_session):
            await bot._handle_sdp_from_browser(sdp_data)

            # Should forward to signaling server
            mock_aiohttp_session.post.assert_called_once()
            call_args = mock_aiohttp_session.post.call_args
            assert 'browser-offer' in call_args[0][0]

    @pytest.mark.asyncio
    async def test_handle_ice_candidate(self, mock_playwright, google_meet_url, mock_aiohttp_session):
        """Test handling ICE candidate from browser"""
        bot = MeetingBot(google_meet_url, "TestBot")

        ice_data = {
            'candidate': 'candidate:1 1 UDP 2130706431 192.168.1.1 54321 typ host',
            'sdpMLineIndex': 0,
            'sdpMid': 'audio'
        }

        with patch('aiohttp.ClientSession', return_value=mock_aiohttp_session):
            await bot._handle_ice_from_browser(ice_data)

            # Should forward to signaling server
            mock_aiohttp_session.post.assert_called_once()
            call_args = mock_aiohttp_session.post.call_args
            assert 'browser-ice' in call_args[0][0]


class TestBotConfig:
    """Test bot configuration"""

    def test_bot_config_creation(self):
        """Test creating BotConfig dataclass"""
        config = BotConfig(
            meeting_url="https://meet.google.com/test",
            bot_name="TestBot",
            platform=Platform.GOOGLE_MEET,
            signaling_url="http://localhost:9001",
            headless=False
        )

        assert config.meeting_url == "https://meet.google.com/test"
        assert config.bot_name == "TestBot"
        assert config.platform == Platform.GOOGLE_MEET
        assert config.headless is False

    def test_bot_config_defaults(self):
        """Test default values in BotConfig"""
        config = BotConfig(
            meeting_url="https://meet.google.com/test",
            bot_name="TestBot",
            platform=Platform.GOOGLE_MEET
        )

        assert config.signaling_url == "http://localhost:9001"
        assert config.headless is False


class TestPlatformDetection:
    """Test platform detection from URLs"""

    @pytest.mark.parametrize("url,expected_platform", [
        ("https://meet.google.com/abc-defg-hij", Platform.GOOGLE_MEET),
        ("https://meet.google.com/xyz-1234-abc", Platform.GOOGLE_MEET),
        ("https://teams.microsoft.com/l/meetup-join/19%3ameeting", Platform.TEAMS),
        ("https://teams.live.com/meet/123456", Platform.TEAMS),
    ])
    def test_detect_platform(self, url, expected_platform):
        """Test platform detection from various URLs"""
        bot = MeetingBot(url, "Bot")
        assert bot.platform == expected_platform

    def test_unsupported_platform_raises_error(self):
        """Test that unsupported platforms raise ValueError"""
        unsupported_urls = [
            "https://zoom.us/j/123456",
            "https://webex.com/meet/test",
            "https://example.com/meeting"
        ]

        for url in unsupported_urls:
            with pytest.raises(ValueError, match="Unsupported meeting URL"):
                MeetingBot(url, "Bot")
