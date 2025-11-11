// Browser Audio Bridge - Minimal JavaScript for audio capture
// This runs in the browser context and handles:
// 1. Finding and capturing meeting audio streams
// 2. Creating WebRTC peer connection to GStreamer
// 3. Sending SDP/ICE to Python via exposed functions

(async function() {
    console.log('🔧 [AudioBridge] Initializing...');

    // Helper: Find media elements with active audio
    function findMediaElements() {
        const elements = Array.from(document.querySelectorAll('audio, video'));
        return elements.filter(el =>
            !el.paused &&
            el.srcObject instanceof MediaStream &&
            el.srcObject.getAudioTracks().length > 0
        );
    }

    // Helper: Wait for media elements to appear
    async function waitForMediaElements(maxRetries = 15, delay = 2000) {
        for (let i = 0; i < maxRetries; i++) {
            const elements = findMediaElements();
            if (elements.length > 0) {
                console.log(`✅ [AudioBridge] Found ${elements.length} audio streams after ${i + 1} attempts`);
                return elements;
            }
            console.log(`⏳ [AudioBridge] Waiting for audio streams... (${i + 1}/${maxRetries})`);
            await new Promise(r => setTimeout(r, delay));
        }
        return [];
    }

    // Step 1: Wait for media elements
    const mediaElements = await waitForMediaElements();

    if (mediaElements.length === 0) {
        console.error('❌ [AudioBridge] No audio streams found after waiting');
        return;
    }

    console.log(`📊 [AudioBridge] Processing ${mediaElements.length} audio streams`);

    // Step 2: Create combined audio stream
    const audioContext = new AudioContext({ sampleRate: 48000 });
    const destination = audioContext.createMediaStreamDestination();

    let sourcesConnected = 0;
    mediaElements.forEach((element, index) => {
        try {
            const stream = element.srcObject;
            if (stream instanceof MediaStream && stream.getAudioTracks().length > 0) {
                const source = audioContext.createMediaStreamSource(stream);
                source.connect(destination);
                sourcesConnected++;
                console.log(`🔗 [AudioBridge] Connected stream ${index + 1}/${mediaElements.length}`);
            }
        } catch (error) {
            console.error(`❌ [AudioBridge] Failed to connect stream ${index + 1}:`, error);
        }
    });

    if (sourcesConnected === 0) {
        console.error('❌ [AudioBridge] No audio sources could be connected');
        return;
    }

    const combinedStream = destination.stream;
    console.log(`✅ [AudioBridge] Combined ${sourcesConnected} audio streams`);

    // Step 3: Create WebRTC peer connection (local, no STUN)
    const peerConnection = new RTCPeerConnection({
        iceServers: []  // Local connection only
    });

    // Add audio tracks from meeting
    combinedStream.getTracks().forEach(track => {
        console.log(`➕ [AudioBridge] Adding track: ${track.kind} - ${track.label}`);
        peerConnection.addTrack(track, combinedStream);
    });

    // Step 4: Handle ICE candidates
    peerConnection.onicecandidate = (event) => {
        if (event.candidate) {
            console.log('🧊 [AudioBridge] ICE candidate:', event.candidate.candidate.substring(0, 50) + '...');

            // Send to Python
            if (window.sendICECandidate) {
                window.sendICECandidate({
                    candidate: event.candidate.candidate,
                    sdpMLineIndex: event.candidate.sdpMLineIndex,
                    sdpMid: event.candidate.sdpMid
                });
            }
        } else {
            console.log('✅ [AudioBridge] ICE gathering complete');
        }
    };

    // Step 5: Handle connection state changes
    peerConnection.onconnectionstatechange = () => {
        console.log(`🔄 [AudioBridge] Connection state: ${peerConnection.connectionState}`);
    };

    peerConnection.oniceconnectionstatechange = () => {
        console.log(`🔄 [AudioBridge] ICE state: ${peerConnection.iceConnectionState}`);
    };

    // Step 6: Create offer for receiving audio from GStreamer too
    console.log('📝 [AudioBridge] Creating SDP offer...');
    const offer = await peerConnection.createOffer({
        offerToReceiveAudio: true,  // Also receive audio from GStreamer
        offerToReceiveVideo: false
    });

    await peerConnection.setLocalDescription(offer);
    console.log('✅ [AudioBridge] Local description set');

    // Step 7: Send SDP offer to Python
    if (window.sendSDPOffer) {
        console.log('📤 [AudioBridge] Sending SDP offer to Python...');
        await window.sendSDPOffer({
            type: offer.type,
            sdp: offer.sdp
        });
        console.log('✅ [AudioBridge] SDP offer sent');
    } else {
        console.error('❌ [AudioBridge] sendSDPOffer function not found');
    }

    // Step 8: Function to handle SDP answer from GStreamer (via Python)
    window.handleSDPAnswer = async (answer) => {
        console.log('📥 [AudioBridge] Received SDP answer from Python');

        try {
            await peerConnection.setRemoteDescription(new RTCSessionDescription(answer));
            console.log('✅ [AudioBridge] Remote description set - WebRTC connection established!');
        } catch (error) {
            console.error('❌ [AudioBridge] Failed to set remote description:', error);
        }
    };

    // Step 9: Handle incoming audio track from GStreamer
    peerConnection.ontrack = (event) => {
        console.log('🎵 [AudioBridge] Receiving audio track from GStreamer');
        console.log('   Track kind:', event.track.kind);
        console.log('   Track label:', event.track.label);
        console.log('   Streams:', event.streams.length);

        if (event.track.kind === 'audio') {
            // Create audio element to play the received stream
            const remoteAudio = new Audio();
            remoteAudio.srcObject = event.streams[0];

            // Play the audio (this will output to the system's speakers/headphones)
            remoteAudio.play()
                .then(() => console.log('✅ [AudioBridge] Playing audio from GStreamer'))
                .catch(err => console.error('❌ [AudioBridge] Failed to play audio:', err));

            // TODO: To inject this into the meeting as microphone input,
            // we need to replace the microphone track in the meeting's peer connection
            // This is platform-specific and more complex
        }
    };

    // Step 10: Monitor audio levels (for debugging)
    const analyser = audioContext.createAnalyser();
    analyser.fftSize = 256;
    destination.connect(analyser);

    const dataArray = new Uint8Array(analyser.frequencyBinCount);
    let lastLogTime = 0;

    function checkAudioLevel() {
        analyser.getByteFrequencyData(dataArray);
        const average = dataArray.reduce((a, b) => a + b) / dataArray.length;

        // Log every 5 seconds
        const now = Date.now();
        if (now - lastLogTime > 5000) {
            console.log(`📊 [AudioBridge] Audio level: ${average.toFixed(1)}/255`);
            lastLogTime = now;
        }

        requestAnimationFrame(checkAudioLevel);
    }

    checkAudioLevel();

    console.log('✅ [AudioBridge] Initialization complete');
    console.log('🎧 [AudioBridge] Now capturing and forwarding meeting audio...');

})().catch(error => {
    console.error('❌ [AudioBridge] Fatal error:', error);
});
