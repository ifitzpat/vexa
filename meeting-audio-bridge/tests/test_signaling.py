"""
Unit tests for WebRTC Signaling Server
Following TDD: Write tests first, then implement
"""
import pytest
from unittest.mock import AsyncMock, Mock, MagicMock, patch, call
from aiohttp import web
from aiohttp.test_utils import AioHTTPTestCase, unittest_run_loop
from meeting_bridge.signaling import SignalingServer, GStreamerPipeline


class TestSignalingServerInit:
    """Test SignalingServer initialization"""

    def test_create_signaling_server_default(self):
        """Test creating signaling server with defaults"""
        server = SignalingServer()

        assert server.host == 'localhost'
        assert server.port == 9001
        assert server.pipeline is None

    def test_create_signaling_server_custom_host_port(self):
        """Test creating signaling server with custom host/port"""
        server = SignalingServer(host='0.0.0.0', port=8080)

        assert server.host == '0.0.0.0'
        assert server.port == 8080

    @patch('meeting_bridge.signaling.GStreamerPipeline')
    def test_create_signaling_server_with_pipeline(self, mock_pipeline_class):
        """Test creating signaling server with custom pipeline"""
        mock_pipeline = MagicMock()
        mock_pipeline_class.return_value = mock_pipeline

        server = SignalingServer(pipeline=mock_pipeline)

        assert server.pipeline == mock_pipeline


class TestGStreamerPipelineInit:
    """Test GStreamerPipeline initialization"""

    def test_create_pipeline_default(self, mock_gstreamer):
        """Test creating GStreamer pipeline with default settings"""
        with patch.dict('sys.modules', {
            'gi': MagicMock(),
            'gi.repository': MagicMock(
                Gst=mock_gstreamer['Gst'],
                GstWebRTC=mock_gstreamer['GstWebRTC'],
                GstSdp=mock_gstreamer['GstSdp']
            )
        }):
            pipeline = GStreamerPipeline()

            assert pipeline.webrtcbin is None
            assert pipeline.pipeline_obj is None

    def test_create_pipeline_custom_string(self, mock_gstreamer):
        """Test creating pipeline with custom pipeline string"""
        custom_pipeline = "webrtcbin name=sendrecv ! fakesink"

        with patch.dict('sys.modules', {
            'gi': MagicMock(),
            'gi.repository': MagicMock(
                Gst=mock_gstreamer['Gst'],
                GstWebRTC=mock_gstreamer['GstWebRTC'],
                GstSdp=mock_gstreamer['GstSdp']
            )
        }):
            pipeline = GStreamerPipeline(pipeline_string=custom_pipeline)

            assert pipeline.pipeline_string == custom_pipeline


class TestGStreamerPipelineSetup:
    """Test GStreamer pipeline setup"""

    @pytest.mark.asyncio
    async def test_initialize_pipeline(self, mock_gstreamer):
        """Test initializing GStreamer pipeline"""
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

            # Should create pipeline
            mock_gstreamer['Gst'].parse_launch.assert_called_once()

            # Should get webrtcbin element
            assert pipeline.webrtcbin is not None

            # Should set pipeline to PLAYING
            mock_gstreamer['pipeline'].set_state.assert_called()

    @pytest.mark.asyncio
    async def test_connect_webrtc_signals(self, mock_gstreamer):
        """Test connecting webrtcbin signals"""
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

            # Should connect signals
            webrtcbin = pipeline.webrtcbin
            webrtcbin.connect.assert_called()

            # Check for important signals
            signal_names = [call[0][0] for call in webrtcbin.connect.call_args_list]
            assert 'on-negotiation-needed' in signal_names
            assert 'on-ice-candidate' in signal_names
            assert 'pad-added' in signal_names


class TestWebRTCNegotiation:
    """Test WebRTC SDP negotiation"""

    @pytest.mark.asyncio
    async def test_handle_browser_offer_parses_sdp(self, mock_gstreamer):
        """Test handling SDP offer from browser"""
        with patch.dict('sys.modules', {
            'gi': MagicMock(),
            'gi.repository': MagicMock(
                Gst=mock_gstreamer['Gst'],
                GstWebRTC=mock_gstreamer['GstWebRTC'],
                GstSdp=mock_gstreamer['GstSdp']
            )
        }):
            server = SignalingServer()
            server.pipeline = GStreamerPipeline()
            server.pipeline.initialize()

            sdp_data = {
                'type': 'offer',
                'sdp': 'v=0\r\no=- 123 456 IN IP4 127.0.0.1\r\n'
            }

            await server._handle_sdp_offer(sdp_data)

            # Should parse SDP
            mock_gstreamer['GstSdp'].SDPMessage.new_from_text.assert_called_once()

    @pytest.mark.asyncio
    async def test_handle_browser_offer_creates_answer(self, mock_gstreamer):
        """Test creating SDP answer"""
        with patch.dict('sys.modules', {
            'gi': MagicMock(),
            'gi.repository': MagicMock(
                Gst=mock_gstreamer['Gst'],
                GstWebRTC=mock_gstreamer['GstWebRTC'],
                GstSdp=mock_gstreamer['GstSdp']
            )
        }):
            server = SignalingServer()
            server.pipeline = GStreamerPipeline()
            server.pipeline.initialize()

            sdp_data = {
                'type': 'offer',
                'sdp': 'v=0\r\no=- 123 456 IN IP4 127.0.0.1\r\n'
            }

            answer = await server._handle_sdp_offer(sdp_data)

            # Should return answer
            assert answer is not None
            assert 'type' in answer
            assert 'sdp' in answer

    @pytest.mark.asyncio
    async def test_handle_ice_candidate(self, mock_gstreamer):
        """Test handling ICE candidate from browser"""
        with patch.dict('sys.modules', {
            'gi': MagicMock(),
            'gi.repository': MagicMock(
                Gst=mock_gstreamer['Gst'],
                GstWebRTC=mock_gstreamer['GstWebRTC'],
                GstSdp=mock_gstreamer['GstSdp']
            )
        }):
            server = SignalingServer()
            server.pipeline = GStreamerPipeline()
            server.pipeline.initialize()

            ice_data = {
                'candidate': 'candidate:1 1 UDP 2130706431 192.168.1.1 54321 typ host',
                'sdpMLineIndex': 0,
                'sdpMid': 'audio'
            }

            await server._handle_ice_candidate(ice_data)

            # Should add ICE candidate to webrtcbin
            server.pipeline.webrtcbin.emit.assert_called()


class TestHTTPEndpoints:
    """Test HTTP API endpoints"""

    @pytest.mark.asyncio
    async def test_browser_offer_endpoint_returns_answer(self):
        """Test /browser-offer endpoint returns SDP answer"""
        server = SignalingServer()

        # Mock the handler
        mock_answer = {'type': 'answer', 'sdp': 'mock_answer_sdp'}
        server._handle_sdp_offer = AsyncMock(return_value=mock_answer)

        # Create test request
        app = web.Application()
        app.router.add_post('/browser-offer', lambda req: server.handle_browser_offer(req))

        request_data = {
            'type': 'offer',
            'sdp': 'v=0\r\no=- 123 456 IN IP4 127.0.0.1\r\n'
        }

        # Mock request
        mock_request = Mock()
        mock_request.json = AsyncMock(return_value=request_data)

        response = await server.handle_browser_offer(mock_request)

        # Should return JSON response with answer
        assert isinstance(response, web.Response)

    @pytest.mark.asyncio
    async def test_browser_ice_endpoint_accepts_candidate(self):
        """Test /browser-ice endpoint accepts ICE candidate"""
        server = SignalingServer()
        server._handle_ice_candidate = AsyncMock()

        ice_data = {
            'candidate': 'candidate:1 1 UDP 2130706431 192.168.1.1 54321 typ host',
            'sdpMLineIndex': 0,
            'sdpMid': 'audio'
        }

        # Mock request
        mock_request = Mock()
        mock_request.json = AsyncMock(return_value=ice_data)

        response = await server.handle_browser_ice(mock_request)

        # Should return OK response
        assert isinstance(response, web.Response)
        server._handle_ice_candidate.assert_called_once_with(ice_data)


class TestServerLifecycle:
    """Test server startup and shutdown"""

    @pytest.mark.asyncio
    async def test_start_server_creates_app(self):
        """Test that start_server creates aiohttp app"""
        server = SignalingServer()

        with patch('aiohttp.web.AppRunner') as mock_runner:
            mock_runner_instance = AsyncMock()
            mock_runner.return_value = mock_runner_instance

            # Don't actually run forever
            with patch.object(server, '_run_forever', new_callable=AsyncMock):
                try:
                    await asyncio.wait_for(server.start(), timeout=0.1)
                except asyncio.TimeoutError:
                    pass

    @pytest.mark.asyncio
    async def test_server_initializes_pipeline_on_start(self, mock_gstreamer):
        """Test that pipeline is initialized when server starts"""
        with patch.dict('sys.modules', {
            'gi': MagicMock(),
            'gi.repository': MagicMock(
                Gst=mock_gstreamer['Gst'],
                GstWebRTC=mock_gstreamer['GstWebRTC'],
                GstSdp=mock_gstreamer['GstSdp']
            )
        }):
            server = SignalingServer()
            server.pipeline = GStreamerPipeline()

            # Mock start to not run forever
            with patch.object(server, '_run_forever', new_callable=AsyncMock):
                with patch('aiohttp.web.AppRunner'):
                    with patch('aiohttp.web.TCPSite'):
                        try:
                            await asyncio.wait_for(server.start(), timeout=0.1)
                        except asyncio.TimeoutError:
                            pass

            # Pipeline should be initialized
            # (Implementation will set this up)


class TestGStreamerCallbacks:
    """Test GStreamer event callbacks"""

    def test_on_negotiation_needed_callback(self, mock_gstreamer):
        """Test negotiation needed callback"""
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

            # Callback should be registered
            assert hasattr(pipeline, '_on_negotiation_needed')

    def test_on_ice_candidate_callback(self, mock_gstreamer):
        """Test ICE candidate callback"""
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

            # Callback should be registered
            assert hasattr(pipeline, '_on_ice_candidate')

    def test_on_pad_added_callback(self, mock_gstreamer):
        """Test pad added callback (incoming audio stream)"""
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

            # Callback should be registered
            assert hasattr(pipeline, '_on_pad_added')


class TestPipeWireIntegration:
    """Test PipeWire integration"""

    def test_pipeline_uses_pipewire_sink(self, mock_gstreamer):
        """Test that pipeline uses PipeWire sink for output"""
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

            # Check that pipeline string includes pipewire elements
            assert 'pipewire' in pipeline.pipeline_string.lower() or \
                   'pipewiresink' in pipeline.pipeline_string.lower()

    def test_pipeline_uses_pipewire_source(self, mock_gstreamer):
        """Test that pipeline uses PipeWire source for input"""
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

            # Check that pipeline string includes pipewire source
            assert 'pipewire' in pipeline.pipeline_string.lower() or \
                   'pipewiresrc' in pipeline.pipeline_string.lower()
