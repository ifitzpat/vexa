"""
Pytest configuration and shared fixtures
"""
import pytest
import asyncio
from unittest.mock import AsyncMock, Mock, MagicMock


@pytest.fixture
def mock_playwright():
    """Mock Playwright browser instance"""
    mock_pw = AsyncMock()
    mock_browser = AsyncMock()
    mock_page = AsyncMock()

    # Setup mock chain
    mock_pw.chromium.launch = AsyncMock(return_value=mock_browser)
    mock_browser.new_page = AsyncMock(return_value=mock_page)
    mock_page.goto = AsyncMock()
    mock_page.fill = AsyncMock()
    mock_page.click = AsyncMock()
    mock_page.wait_for_selector = AsyncMock()
    mock_page.wait_for_timeout = AsyncMock()
    mock_page.evaluate = AsyncMock()
    mock_page.expose_function = AsyncMock()
    mock_page.screenshot = AsyncMock()

    return {
        'playwright': mock_pw,
        'browser': mock_browser,
        'page': mock_page
    }


@pytest.fixture
def google_meet_url():
    """Sample Google Meet URL"""
    return "https://meet.google.com/abc-defg-hij"


@pytest.fixture
def teams_url():
    """Sample Teams URL"""
    return "https://teams.microsoft.com/l/meetup-join/19%3ameeting_abc123"


@pytest.fixture
def bot_config():
    """Sample bot configuration"""
    return {
        'bot_name': 'TestBot',
        'signaling_url': 'http://localhost:9001',
        'headless': False
    }


@pytest.fixture
def mock_aiohttp_session():
    """Mock aiohttp client session"""
    mock_session = AsyncMock()
    mock_response = AsyncMock()
    mock_response.json = AsyncMock(return_value={'type': 'answer', 'sdp': 'mock_sdp'})
    mock_response.text = AsyncMock(return_value='OK')

    mock_session.post = AsyncMock(return_value=mock_response)
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=None)

    return mock_session


@pytest.fixture
def mock_gstreamer():
    """Mock GStreamer components"""
    import sys
    from unittest.mock import MagicMock

    # Mock gi.repository modules
    mock_gst = MagicMock()
    mock_gst_webrtc = MagicMock()
    mock_gst_sdp = MagicMock()

    # Mock parse_launch
    mock_pipeline = MagicMock()
    mock_webrtcbin = MagicMock()
    mock_pipeline.get_by_name = MagicMock(return_value=mock_webrtcbin)
    mock_pipeline.set_state = MagicMock()
    mock_gst.parse_launch = MagicMock(return_value=mock_pipeline)

    # Mock SDP creation
    mock_sdp_msg = MagicMock()
    mock_gst_sdp.SDPMessage.new_from_text = MagicMock(return_value=(0, mock_sdp_msg))

    return {
        'Gst': mock_gst,
        'GstWebRTC': mock_gst_webrtc,
        'GstSdp': mock_gst_sdp,
        'pipeline': mock_pipeline,
        'webrtcbin': mock_webrtcbin
    }


@pytest.fixture
async def event_loop():
    """Create an event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()
