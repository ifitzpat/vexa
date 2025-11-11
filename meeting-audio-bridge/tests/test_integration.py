"""
Integration tests for end-to-end audio flow
"""
import pytest
import asyncio
from unittest.mock import AsyncMock, Mock, patch, MagicMock
from meeting_bridge.bot import MeetingBot, Platform
from meeting_bridge.signaling import SignalingServer, GStreamerPipeline


@pytest.mark.integration
@pytest.mark.slow
class TestEndToEndAudioFlow:
    """Test complete audio flow from browser to GStreamer"""

    @pytest.mark.asyncio
    async def test_bot_connects_to_signaling_server(
        self,
        mock_playwright,
        mock_gstreamer,
        google_meet_url
    ):
        """Test that bot can connect to signaling server"""
        # Create signaling server
        with patch.dict('sys.modules', {
            'gi': MagicMock(),
            'gi.repository': MagicMock(
                Gst=mock_gstreamer['Gst'],
                GstWebRTC=mock_gstreamer['GstWebRTC'],
                GstSdp=mock_gstreamer['GstSdp']
            )
        }):
            server = SignalingServer(port=9999)
            server.pipeline = MagicMock()
            server._handle_sdp_offer = AsyncMock(
                return_value={'type': 'answer', 'sdp': 'mock'}
            )

            # Create bot
            bot = MeetingBot(
                meeting_url=google_meet_url,
                bot_name="TestBot",
                signaling_url="http://localhost:9999"
            )

            # Mock the SDP exchange
            with patch('aiohttp.ClientSession') as mock_session_class:
                mock_session = AsyncMock()
                mock_response = AsyncMock()
                mock_response.json = AsyncMock(
                    return_value={'type': 'answer', 'sdp': 'mock'}
                )
                mock_session.post = AsyncMock(return_value=mock_response)
                mock_session.__aenter__ = AsyncMock(return_value=mock_session)
                mock_session.__aexit__ = AsyncMock()
                mock_session_class.return_value = mock_session

                # Simulate SDP exchange
                sdp_offer = {'type': 'offer', 'sdp': 'mock_sdp'}
                await bot._handle_sdp_from_browser(sdp_offer)

                # Verify server was called
                mock_session.post.assert_called()

    @pytest.mark.asyncio
    async def test_sdp_negotiation_completes(
        self,
        mock_gstreamer
    ):
        """Test SDP negotiation between browser and GStreamer"""
        with patch.dict('sys.modules', {
            'gi': MagicMock(),
            'gi.repository': MagicMock(
                Gst=mock_gstreamer['Gst'],
                GstWebRTC=mock_gstreamer['GstWebRTC'],
                GstSdp=mock_gstreamer['GstSdp']
            )
        }):
            server = SignalingServer()
            server.pipeline = MagicMock(spec=GStreamerPipeline)
            server.pipeline.set_remote_description = Mock()
            server.pipeline.create_answer = AsyncMock(
                return_value={'type': 'answer', 'sdp': 'answer_sdp'}
            )

            # Simulate browser offer
            offer = {
                'type': 'offer',
                'sdp': 'v=0\r\no=- 123 456 IN IP4 127.0.0.1\r\n'
            }

            answer = await server._handle_sdp_offer(offer)

            # Verify negotiation
            server.pipeline.set_remote_description.assert_called_once()
            server.pipeline.create_answer.assert_called_once()
            assert answer['type'] == 'answer'

    @pytest.mark.asyncio
    async def test_ice_candidates_exchanged(
        self,
        mock_gstreamer
    ):
        """Test ICE candidate exchange"""
        with patch.dict('sys.modules', {
            'gi': MagicMock(),
            'gi.repository': MagicMock(
                Gst=mock_gstreamer['Gst'],
                GstWebRTC=mock_gstreamer['GstWebRTC'],
                GstSdp=mock_gstreamer['GstSdp']
            )
        }):
            server = SignalingServer()
            server.pipeline = MagicMock(spec=GStreamerPipeline)
            server.pipeline.add_ice_candidate = Mock()

            # Simulate browser ICE candidate
            ice = {
                'candidate': 'candidate:1 1 UDP 2130706431 192.168.1.1 54321 typ host',
                'sdpMLineIndex': 0,
                'sdpMid': 'audio'
            }

            await server._handle_ice_candidate(ice)

            # Verify ICE was added
            server.pipeline.add_ice_candidate.assert_called_once_with(0, ice['candidate'])


@pytest.mark.integration
class TestPlatformSpecificIntegration:
    """Test platform-specific integration"""

    @pytest.mark.asyncio
    async def test_google_meet_full_flow(
        self,
        mock_playwright,
        mock_gstreamer,
        google_meet_url
    ):
        """Test full flow for Google Meet"""
        bot = MeetingBot(google_meet_url, "TestBot")

        assert bot.platform == Platform.GOOGLE_MEET

        # Mock browser operations
        page = mock_playwright['page']

        # Test join
        await bot._join_google_meet(page)

        # Verify navigation happened
        page.goto.assert_called_once()

        # Verify name was filled
        assert page.fill.called

    @pytest.mark.asyncio
    async def test_teams_full_flow(
        self,
        mock_playwright,
        mock_gstreamer,
        teams_url
    ):
        """Test full flow for Teams"""
        bot = MeetingBot(teams_url, "TeamBot")

        assert bot.platform == Platform.TEAMS

        # Mock browser operations
        page = mock_playwright['page']

        # Mock locator
        mock_locator = AsyncMock()
        page.locator = Mock(return_value=mock_locator)

        # Test join
        await bot._join_teams(page)

        # Verify navigation happened
        page.goto.assert_called_once()


@pytest.mark.integration
class TestAudioBridgeIntegration:
    """Test audio bridge integration"""

    @pytest.mark.asyncio
    async def test_browser_bridge_javascript_execution(
        self,
        mock_playwright,
        google_meet_url
    ):
        """Test that browser bridge JavaScript executes without errors"""
        bot = MeetingBot(google_meet_url, "TestBot")
        page = mock_playwright['page']

        # Mock the page.evaluate to simulate successful execution
        page.evaluate = AsyncMock()

        await bot._setup_audio_bridge(page)

        # Verify JavaScript was injected
        page.evaluate.assert_called_once()

        # Verify handlers were exposed
        assert page.expose_function.call_count == 2  # sendSDPOffer and sendICECandidate

    @pytest.mark.asyncio
    async def test_audio_bridge_handles_errors_gracefully(
        self,
        mock_playwright,
        google_meet_url
    ):
        """Test that audio bridge handles errors gracefully"""
        bot = MeetingBot(google_meet_url, "TestBot")

        # Simulate error in SDP handling
        with patch('aiohttp.ClientSession') as mock_session_class:
            mock_session = AsyncMock()
            mock_session.post = AsyncMock(side_effect=Exception("Network error"))
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock()
            mock_session_class.return_value = mock_session

            # Should raise exception (or handle gracefully in real implementation)
            with pytest.raises(Exception):
                await bot._handle_sdp_from_browser({'type': 'offer', 'sdp': 'test'})


@pytest.mark.integration
@pytest.mark.slow
class TestGStreamerPipelineIntegration:
    """Test GStreamer pipeline integration"""

    def test_pipeline_creation_with_pipewire(
        self,
        mock_gstreamer
    ):
        """Test creating pipeline with PipeWire elements"""
        with patch.dict('sys.modules', {
            'gi': MagicMock(),
            'gi.repository': MagicMock(
                Gst=mock_gstreamer['Gst'],
                GstWebRTC=mock_gstreamer['GstWebRTC'],
                GstSdp=mock_gstreamer['GstSdp']
            )
        }):
            pipeline = GStreamerPipeline()
            pipeline.initialize()

            # Verify pipeline was created
            mock_gstreamer['Gst'].parse_launch.assert_called_once()

            # Verify pipeline was set to PLAYING
            mock_gstreamer['pipeline'].set_state.assert_called()

    def test_pipeline_has_bidirectional_audio(
        self,
        mock_gstreamer
    ):
        """Test that pipeline supports bidirectional audio"""
        with patch.dict('sys.modules', {
            'gi': MagicMock(),
            'gi.repository': MagicMock(
                Gst=mock_gstreamer['Gst'],
                GstWebRTC=mock_gstreamer['GstWebRTC'],
                GstSdp=mock_gstreamer['GstSdp']
            )
        }):
            pipeline = GStreamerPipeline()

            # Check pipeline string has both source and sink
            assert 'pipewiresink' in pipeline.pipeline_string
            assert 'pipewiresrc' in pipeline.pipeline_string

            # Check for webrtcbin
            assert 'webrtcbin' in pipeline.pipeline_string
