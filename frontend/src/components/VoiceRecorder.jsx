import { useState, useRef } from "react";

// onRecordingComplete(blob) — called with the recorded audio Blob
export default function VoiceRecorder({ onRecordingComplete }) {
  const [status, setStatus]   = useState("idle"); // idle | recording | done
  const [audioUrl, setAudioUrl] = useState(null);
  const mediaRecorder = useRef(null);
  const chunks        = useRef([]);

  async function startRecording() {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorder.current = new MediaRecorder(stream);
      chunks.current = [];

      mediaRecorder.current.ondataavailable = (e) => {
        if (e.data.size > 0) chunks.current.push(e.data);
      };

      mediaRecorder.current.onstop = () => {
        const blob = new Blob(chunks.current, { type: "audio/webm" });
        const url  = URL.createObjectURL(blob);
        setAudioUrl(url);
        setStatus("done");
        onRecordingComplete?.(blob);
        // stop all mic tracks
        stream.getTracks().forEach((t) => t.stop());
      };

      mediaRecorder.current.start();
      setStatus("recording");
    } catch (err) {
      console.error("Microphone error:", err);
      alert("Could not access microphone. Please check permissions.");
    }
  }

  function stopRecording() {
    mediaRecorder.current?.stop();
  }

  function reset() {
    setStatus("idle");
    setAudioUrl(null);
    chunks.current = [];
  }

  return (
    <div className="voice-recorder">
      <div className="voice-recorder__controls">
        {status === "idle" && (
          <button className="btn btn--record" onClick={startRecording}>
            <span className="btn-icon">🎙️</span> Start Recording
          </button>
        )}

        {status === "recording" && (
          <button className="btn btn--stop" onClick={stopRecording}>
            <span className="btn-icon recording-pulse">⏹</span> Stop
          </button>
        )}

        {status === "done" && (
          <button className="btn btn--ghost" onClick={reset}>
            🔄 Re-record
          </button>
        )}
      </div>

      {status === "recording" && (
        <p className="voice-recorder__hint recording-pulse">Recording…</p>
      )}

      {audioUrl && (
        <div className="voice-recorder__playback">
          <audio controls src={audioUrl} />
        </div>
      )}
    </div>
  );
}
