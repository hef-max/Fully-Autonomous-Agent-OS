import * as THREE from "https://cdn.jsdelivr.net/npm/three@0.182.0/build/three.module.js";
import { GLTFLoader } from "https://cdn.jsdelivr.net/npm/three@0.182.0/examples/jsm/loaders/GLTFLoader.js";
import { DRACOLoader } from "https://cdn.jsdelivr.net/npm/three@0.182.0/examples/jsm/loaders/DRACOLoader.js";

// ======================
// BASIC SETUP
// ======================
const container = document.getElementById("scene");

const scene = new THREE.Scene();
scene.background = null;

// CAMERA
const camera = new THREE.PerspectiveCamera(
  55,
  container.clientWidth / container.clientHeight,
  0.1,
  100
);
camera.position.set(0, 1.6, 3.2);

// RENDERER
const renderer = new THREE.WebGLRenderer({
  alpha: true,
  antialias: true
});
renderer.setSize(container.clientWidth, container.clientHeight);
renderer.setPixelRatio(window.devicePixelRatio);
renderer.outputColorSpace = THREE.SRGBColorSpace;
container.appendChild(renderer.domElement);

// ======================
// LIGHTING
// ======================
const hemiLight = new THREE.HemisphereLight(0xffffff, 0x444444, 1.2);
scene.add(hemiLight);

const dirLight = new THREE.DirectionalLight(0xffffff, 1.5);
dirLight.position.set(3, 5, 2);
scene.add(dirLight);

// ======================
// MODEL + ANIMATION VARIABLES
// ======================
let mixer;
let model;
const clock = new THREE.Clock();

// Setup DRACO Loader (untuk kompresi GLB)
const dracoLoader = new DRACOLoader();
dracoLoader.setDecoderPath('https://www.gstatic.com/draco/versioned/decoders/1.5.6/');
dracoLoader.preload();

// Setup GLTF Loader dengan DRACO support
const loader = new GLTFLoader();
loader.setDRACOLoader(dracoLoader);

// ======================
// LOAD MODEL & ANIMATIONS
// ======================
console.log("🎬 Starting to load avatar and animations...");

// PRESET 2: Model menghadap belakang (putar 180°)
const AVATAR_CONFIG = {
  position: { x: 0, y: 0, z: 0 },
  rotation: { x: 3, y: Math.PI, z: Math.PI},
  scale: { x: 1, y: 1, z: 1 }
};


function adjustModel(model, config) {
  // Set position
  model.position.set(config.position.x, config.position.y, config.position.z);
  
  // Set rotation
  model.rotation.set(config.rotation.x, config.rotation.y, config.rotation.z);
  
  // Set scale
  model.scale.set(config.scale.x, config.scale.y, config.scale.z);
  
  console.log("📐 Model adjusted:");
  console.log("  Position:", config.position);
  console.log("  Rotation:", {
    x: (config.rotation.x * 180 / Math.PI).toFixed(0) + "°",
    y: (config.rotation.y * 180 / Math.PI).toFixed(0) + "°",
    z: (config.rotation.z * 180 / Math.PI).toFixed(0) + "°"
  });
  console.log("  Scale:", config.scale);
}

// Step 1: Load the avatar model first
loader.load(
  "./models-mira/68499563fbaee0d4b499ba69.glb",
  (gltf) => {
    console.log("✅ Avatar GLB loaded successfully!");
    model = gltf.scene;
    // model.position.set(0, 0, 0);
    // model.scale.set(1, 1, 1);
    // model.rotation.y = Math.PI;

    adjustModel(model, AVATAR_CONFIG);


    scene.add(model);
    console.log("✅ Avatar model added to scene");

    // Check if avatar has built-in animations
    if (gltf.animations && gltf.animations.length > 0) {
      console.log(`📦 Found ${gltf.animations.length} animation(s) in avatar.glb`);
      setupAnimations(gltf.animations);
    } else {
      console.log("⚠️ No animations in avatar.glb, trying to load from animations.glb...");
      loadSeparateAnimations();
    }
  },
  (progress) => {
    const percent = (progress.loaded / progress.total) * 100;
    console.log(`Loading avatar: ${percent.toFixed(2)}%`);
  },
  (error) => {
    console.error("❌ Avatar GLB load error:", error);
    console.error("Make sure avatar.glb is in the same folder as index.html");
  }
);

// Step 2: Function to load animations from separate file
function loadSeparateAnimations() {
  loader.load(
    "./models-mira/animations.glb",
    (gltf) => {
      console.log("✅ Animations GLB loaded successfully!");
      
      if (gltf.animations && gltf.animations.length > 0) {
        console.log(`📦 Found ${gltf.animations.length} animation(s) in animations.glb`);
        setupAnimations(gltf.animations);
      } else {
        console.warn("⚠️ No animations found in animations.glb");
      }
    },
    (progress) => {
      const percent = (progress.loaded / progress.total) * 100;
      console.log(`Loading animations: ${percent.toFixed(2)}%`);
    },
    (error) => {
      console.error("❌ Animations GLB load error:", error);
      console.log("💡 Tip: Make sure animations.glb exists in the same folder");
      console.log("💡 If you don't have separate animations, the avatar will still display");
    }
  );
}

// Step 3: Setup animations once loaded
function setupAnimations(anims) {
  if (!model) {
    console.error("❌ Model not loaded yet, cannot setup animations");
    return;
  }

  animations = anims; // ⬅️ INI YANG HILANG
  window.animationsReady = true;

  mixer = new THREE.AnimationMixer(model);

  console.log("🎭 Available animations:");
  animations.forEach((clip, index) => {
    console.log(`  ${index + 1}. ${clip.name}`);
  });

  playAnimationByName(animations[2].name);
}


// ======================
// ANIMATION LOOP
// ======================
function animate() {
  requestAnimationFrame(animate);

  const delta = clock.getDelta();
  if (mixer) mixer.update(delta);

  renderer.render(scene, camera);
}

animate();

// ======================
// RESIZE HANDLER
// ======================
window.addEventListener("resize", () => {
  camera.aspect = container.clientWidth / container.clientHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(container.clientWidth, container.clientHeight);
});

// ======================
// VOICE RECORDING
// ======================
let mediaRecorder = null;
let audioChunks = [];
let isRecording = false;
let isListening = false;
let isSpeaking = false;

let audioContext = null;
let analyser = null;
let microphoneStream = null;
const VOL_THRESHOLD = 0.05; // Sesuaikan sensitivitas (0.01 - 0.1)
const SILENCE_DELAY = 1500; // Diam selama 1.5 detik baru stop recording
let silenceTimer = null;

function onTTSEnded() {
  isSpeaking = false; 
  console.log("🔁 TTS ended, ready for next conversation");
  
  // Reset state animasi ke Idle
  playAnimationByName("Idle");
  
  // monitorAudioLevel() sudah jalan terus di background
  // Tinggal tunggu user bicara lagi, auto-detect!
  console.log("✅ Listening for voice input...");
}

// Initialize microphone
async function initMicrophone() {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ 
      audio: {
        echoCancellation: true,
        noiseSuppression: true,
        autoGainControl: true,
        channelCount: 1, // Mono lebih baik untuk STT
        sampleRate: 16000 // Standar industri untuk STT (Whisper/Google)
      } 
    });
    microphoneStream = stream;
    
    // Setup Audio Context untuk deteksi volume
    audioContext = new AudioContext();
    const source = audioContext.createMediaStreamSource(stream);
    analyser = audioContext.createAnalyser();
    analyser.fftSize = 256;
    source.connect(analyser);

    mediaRecorder = new MediaRecorder(stream);
    
    mediaRecorder.ondataavailable = (event) => {
      audioChunks.push(event.data);
    };
    
    mediaRecorder.onstop = async () => {
      const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
      audioChunks = [];
      const reader = new FileReader();
      reader.readAsDataURL(audioBlob);
      reader.onloadend = () => {
        const base64Audio = reader.result.split(',')[1];
        sendVoiceMessage(base64Audio);
      };
    };
    
    console.log("✅ Microphone & Monitor initialized");
    
    // Mulai monitor suara otomatis
    monitorAudioLevel(); 
    
    return true;
  } catch (error) {
    console.error("❌ Microphone error:", error);
    return false;
  }
}

function monitorAudioLevel() {
  const dataArray = new Uint8Array(analyser.frequencyBinCount);
  let lastLogTime = 0;
  
  function check() {
    // 1. Jika AI sedang bicara, JANGAN rekam
    // 2. Jika koneksi putus, JANGAN rekam
    if (isSpeaking || !isConnected) {
      requestAnimationFrame(check);
      return;
    }

    analyser.getByteFrequencyData(dataArray);
    
    let sum = 0;
    for (let i = 0; i < dataArray.length; i++) {
      sum += dataArray[i];
    }
    const average = sum / dataArray.length / 255;
    
    const now = Date.now();
    if (now - lastLogTime > 3000) {
      console.log(`🎧 Monitoring... Volume: ${(average * 100).toFixed(1)}% (threshold: ${(VOL_THRESHOLD * 100).toFixed(1)}%)`);
      lastLogTime = now;
    }

    if (average > VOL_THRESHOLD) {
      if (!isRecording) {
        console.log("🎙️ Voice detected, auto-start recording...");
        startRecording();
      }
      if (silenceTimer) {
        clearTimeout(silenceTimer);
        silenceTimer = null;
      }
    } else {
      if (isRecording && !silenceTimer) {
        silenceTimer = setTimeout(() => {
          console.log("🤫 Silence detected, auto-stop recording...");
          stopRecording();
          silenceTimer = null;
        }, SILENCE_DELAY);
      }
    }

    requestAnimationFrame(check);
  }
  
  check();
  console.log("✅ Voice monitoring started (continuous loop)");
}

// Start recording
function startRecording() {
  // unlockAudio();
  if (!mediaRecorder) {
    console.warn("⚠️ Microphone not initialized");
    initMicrophone().then(success => {
      if (success) startRecording();
    });
    return;
  }
  
  if (isRecording) {
    console.warn("⚠️ Already recording");
    return;
  }
  
  audioChunks = [];
  mediaRecorder.start();
  isRecording = true;
  
  console.log("🎤 Recording started...");
  
  // Change avatar to listening state
  playAnimationByName("Idle");
}

// Stop recording and send
function stopRecording() {
  if (!isRecording) {
    console.warn("⚠️ Not recording");
    return;
  }
  
  mediaRecorder.stop();
  isRecording = false;
  
  console.log("⏹️ Recording stopped, sending...");
  
  // Change to thinking
  playAnimationByName("Angry");
}

// Send voice message to backend
function sendVoiceMessage(audioBase64) {
  if (!isConnected) {
    console.error("❌ Not connected to backend");
    return;
  }
  
  const payload = {
    type: "voice",
    audio: audioBase64,
    timestamp: new Date().toISOString()
  };
  
  ws.send(JSON.stringify(payload));
  console.log("📤 Sent voice message to backend");
}

// Initialize mic on load
setTimeout(() => {
  initMicrophone();
}, 2000);

// ======================
// WEBSOCKET CONNECTION TO BACKEND
// ======================
let ws = null;
let isConnected = false;
let sessionId = `session_${Date.now()}`;
let currentAnimation = null;
let messageQueue = [];

// WebSocket Configuration
const WS_URL = "ws://localhost:8000/ws/" + sessionId;
const RECONNECT_INTERVAL = 3000;

// Connect to backend
function connectToBackend() {
  console.log("🔌 Connecting to backend...");
  
  try {
    ws = new WebSocket(WS_URL);
    
    ws.onopen = () => {
      isConnected = true;
      console.log("✅ Connected to backend server!");
      
      // Process queued messages
      while (messageQueue.length > 0) {
        const msg = messageQueue.shift();
        sendMessage(msg);
      }
    };
    
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      handleBackendMessage(data);
    };
    
    ws.onerror = (error) => {
      console.error("❌ WebSocket error:", error);
    };
    
    ws.onclose = () => {
      isConnected = false;
      console.log("❌ Disconnected from backend");
      console.log("🔄 Reconnecting in 3 seconds...");
      
      // Auto-reconnect
      setTimeout(connectToBackend, RECONNECT_INTERVAL);
    };
    
  } catch (error) {
    console.error("❌ Failed to connect:", error);
    setTimeout(connectToBackend, RECONNECT_INTERVAL);
  }
}

// Send message to backend
function sendMessage(message) {
  if (!isConnected) {
    console.log("⚠️ Not connected, queueing message:", message);
    messageQueue.push(message);
    return;
  }
  
  const payload = {
    type: "chat",
    message: message,
    timestamp: new Date().toISOString()
  };
  
  ws.send(JSON.stringify(payload));
  console.log("📤 Sent to backend:", message);
}

// Handle messages from backend
function handleBackendMessage(data) {
  console.log("📨 Received from backend:", data);
  
  switch (data.type) {
    case "system":
      console.log("💬 System:", data.message);
      console.log("🎤 STT enabled:", data.stt_enabled);
      console.log("🔊 TTS enabled:", data.tts_enabled);
      break;
    
    case "transcription":
      isListening = false;
      console.log("📝 User:", data.text);
      break;
      
    case "state":
      // Change animation based on state
      if (data.animation) {
        playAnimationByName(data.animation);
      }
      console.log("🎭 State changed:", data.state);
      break;
      
    case "response":
      console.log("🤖 AI Response received");
      isSpeaking = true; // KUNCI DISINI
      
      // Trigger event for UI
      window.dispatchEvent(new CustomEvent('mira-response', {
        detail: { message: data.message }
      }));

      // Play talking animation
      if (data.animation) {
        playAnimationByName(data.animation);
      }
      
      // Play audio if available
      if (data.audio) {
        playBase64Wav(data.audio, onTTSEnded);
      } else {
        console.warn("⚠️ No valid audio payload");
      }
      
      // Auto return to idle after duration
      // const duration = data.duration || 3000;
      // setTimeout(() => {
      //   playAnimationByName("Idle");
      // }, duration * 1000);
      
      break;
      
    case "pong":
      // Heartbeat response
      break;
      
    default:
      console.log("❓ Unknown message type:", data.type);
  }
}

let currentAudio = null;

// Play audio from base64
function playAudio(audioBase64) {
  try {
    if (currentAudio) {
      currentAudio.pause();
      currentAudio = null;
    }

    currentAudio = new Audio("data:audio/wav;base64," + audioBase64);

    currentAudio.onplay = () => {
      console.log("🔊 Audio started");
    };

    currentAudio.onended = () => {
      console.log("🔈 Audio ended");
      currentAudio = null;
    };

    currentAudio.onerror = (e) => {
      console.error("❌ Audio element error", e);
    };

    currentAudio.play().catch(err => {
      console.error("❌ Audio play() rejected:", err);
    });

  } catch (error) {
    console.error("❌ Audio playback error:", error);
  }
}

let ttsAudio = new Audio();
ttsAudio.volume = 1.0;

function playBase64Wav(base64, onEnd) {
  const binary = atob(base64);
  const bytes = new Uint8Array(binary.length);

  for (let i = 0; i < binary.length; i++) {
    bytes[i] = binary.charCodeAt(i);
  }

  const blob = new Blob([bytes], { type: "audio/wav" });
  const url = URL.createObjectURL(blob);

  ttsAudio.pause();
  ttsAudio.src = url;
  ttsAudio.currentTime = 0;

  ttsAudio.onended = () => {
    console.log("🔊 audio ended");
    if (onEnd) onEnd();
  };

  ttsAudio.play();
}


let animations = []; // BUKAN {}


// Play animation by name
function playAnimationByName(animationName) {
  if (!mixer || !animations || animations.length === 0) {
    console.warn("⚠️ No animations available");
    return;
  }
  
  console.log("Found animationName:", animationName);

  // Find animation by name (case-insensitive)
  const clip = animations.find(a => {
    return a.name.toLowerCase() === animationName.toLowerCase();
  });

  console.log("Found clip:", clip);
  
  if (clip) {
    // Stop current animation
    if (currentAnimation) {
      currentAnimation.fadeOut(0.3);
    }
    
    // Play new animation
    const action = mixer.clipAction(clip);
    action.reset();
    action.fadeIn(0.3);
    action.play();
    
    currentAnimation = action;
    
    console.log(`▶️ Playing animation: ${clip.name}`);
  } else {
    console.warn(`⚠️ Animation not found: ${animationName}`);
    console.log("Available animations:", animations.map(a => a.name));
  }
}

// Auto-connect on load
setTimeout(() => {
  connectToBackend();
}, 1000);


// ======================
// EXPOSE FUNCTIONS TO GLOBAL SCOPE (for external control)
// ======================
window.MiraControl = {
  sendMessage: sendMessage,
  sendVoice: sendVoiceMessage,
  startRecording: startRecording,
  stopRecording: stopRecording,
  playAnimation: playAnimationByName,
  isConnected: () => isConnected,
  isRecording: () => isRecording,
  getAnimations: () => animations ? animations.map(a => a.name) : []
};

console.log("🎮 Global controls available via window.MiraControl");
console.log("   - startRecording() / stopRecording()");
console.log("   - sendMessage(text)");
console.log("   - playAnimation(name)");

// ======================
// DEBUGGING INFO
// ======================
console.log("🖥️ Renderer initialized");
console.log(`📐 Scene container size: ${container.clientWidth} x ${container.clientHeight}`);
console.log("✅ DRACO Loader enabled (supports compressed GLB files)");
console.log("📍 Expected files:");
console.log("  - avatar.glb (model)");
console.log("  - animations.glb (animations) - optional");