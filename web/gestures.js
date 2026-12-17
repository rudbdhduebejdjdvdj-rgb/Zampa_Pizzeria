import { FilesetResolver, GestureRecognizer, PoseLandmarker } from "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision/vision_bundle.mjs";

const $ = (id) => document.getElementById(id);
const video = $("gesture-video");
const output = $("gesture-output");
const note = $("gesture-note");
const startButton = $("gesture-start");
const stopButton = $("gesture-stop");
const poseToggle = $("pose-enabled");

const GESTURE_MODEL = "https://storage.googleapis.com/mediapipe-models/gesture_recognizer/gesture_recognizer/float16/1/gesture_recognizer.task";
const POSE_MODEL = "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task";

let stream = null;
let visionFiles = null;
let gestureRecognizer = null;
let poseLandmarker = null;
let animationId = 0;
let lastInference = 0;
let running = false;

async function createGestureRecognizer(files) {
  const options = {
    baseOptions: { modelAssetPath: GESTURE_MODEL, delegate: "GPU" },
    runningMode: "VIDEO",
    numHands: 2
  };
  try {
    return await GestureRecognizer.createFromOptions(files, options);
  } catch (gpuError) {
    return await GestureRecognizer.createFromOptions(files, {
      ...options,
      baseOptions: { modelAssetPath: GESTURE_MODEL, delegate: "CPU" }
    });
  }
}

async function createPoseLandmarker(files) {
  const options = {
    baseOptions: { modelAssetPath: POSE_MODEL, delegate: "GPU" },
    runningMode: "VIDEO",
    numPoses: 1
  };
  try {
    return await PoseLandmarker.createFromOptions(files, options);
  } catch (gpuError) {
    return await PoseLandmarker.createFromOptions(files, {
      ...options,
      baseOptions: { modelAssetPath: POSE_MODEL, delegate: "CPU" }
    });
  }
}

function describeGesture(result) {
  const first = result.gestures?.[0]?.[0];
  const hand = result.handedness?.[0]?.[0]?.categoryName;
  if (!first || first.categoryName === "None") return "No se reconoce un gesto";
  const confidence = Math.round((first.score || 0) * 100);
  return hand
    ? first.categoryName + " · " + confidence + "% · mano " + hand
    : first.categoryName + " · " + confidence + "%";
}

function renderLoop() {
  if (!running) return;
  const now = performance.now();
  if (video.readyState >= 2 && now - lastInference >= 100) {
    lastInference = now;
    try {
      const gestureResult = gestureRecognizer.recognizeForVideo(video, now);
      const lines = ["Manos: " + describeGesture(gestureResult)];
      if (poseLandmarker) {
        const poseResult = poseLandmarker.detectForVideo(video, now);
        const landmarks = poseResult.landmarks?.[0];
        lines.push(landmarks ? "Cuerpo: detectado · " + landmarks.length + " puntos" : "Cuerpo: no detectado");
      } else {
        lines.push("Seguimiento corporal: desactivado");
      }
      output.textContent = lines.join("\n");
    } catch (error) {
      output.textContent = "Error de inferencia: " + error.message;
    }
  }
  animationId = requestAnimationFrame(renderLoop);
}

async function startVision() {
  startButton.disabled = true;
  note.textContent = "Solicitando permiso de cámara y cargando modelos...";
  try {
    if (!navigator.mediaDevices?.getUserMedia) {
      throw new Error("El navegador no ofrece cámara en este origen. En el iPhone hará falta HTTPS local.");
    }
    stream = await navigator.mediaDevices.getUserMedia({
      audio: false,
      video: { facingMode: "user", width: { ideal: 640 }, height: { ideal: 480 } }
    });
    video.srcObject = stream;
    await video.play();

    const { FilesetResolver: Resolver } = await import("https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision/vision_bundle.mjs");
    visionFiles = await Resolver.forVisionTasks("https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@latest/wasm");
    gestureRecognizer = await createGestureRecognizer(visionFiles);
    if (poseToggle.checked) poseLandmarker = await createPoseLandmarker(visionFiles);

    running = true;
    lastInference = 0;
    note.textContent = "Reconocimiento activo. Procesamiento local en este navegador; no se guardan imágenes.";
    output.textContent = "Buscando manos...";
    renderLoop();
  } catch (error) {
    stopVision();
    note.textContent = "No se pudo iniciar: " + error.message;
  } finally {
    startButton.disabled = false;
  }
}

function stopVision() {
  running = false;
  if (animationId) cancelAnimationFrame(animationId);
  animationId = 0;
  if (stream) stream.getTracks().forEach((track) => track.stop());
  stream = null;
  video.srcObject = null;
  if (gestureRecognizer) gestureRecognizer.close();
  if (poseLandmarker) poseLandmarker.close();
  gestureRecognizer = null;
  poseLandmarker = null;
  output.textContent = "Cámara apagada";
  note.textContent = "La cámara está desconectada.";
  startButton.disabled = false;
}

startButton.addEventListener("click", startVision);
stopButton.addEventListener("click", stopVision);
poseToggle.addEventListener("change", () => {
  if (running) {
    stopVision();
    note.textContent = "Cambia el seguimiento corporal y vuelve a iniciar el reconocimiento.";
  }
});
