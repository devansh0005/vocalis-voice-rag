import React, { useEffect, useRef } from 'react';

export default function AudioWaveform({ isRecording, analyser }) {
  const canvasRef = useRef(null);
  const animFrameRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    const draw = () => {
      animFrameRef.current = requestAnimationFrame(draw);
      ctx.clearRect(0, 0, canvas.width, canvas.height);

      if (!isRecording || !analyser) {
        // Idle gentle waveform
        const time = Date.now() * 0.003;
        ctx.beginPath();
        ctx.strokeStyle = 'rgba(255, 255, 255, 0.15)';
        ctx.lineWidth = 1.2;
        for (let x = 0; x < canvas.width; x++) {
          const y = canvas.height / 2 + Math.sin(x * 0.06 + time) * 2;
          if (x === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        ctx.stroke();
        return;
      }

      const bufferLength = analyser.frequencyBinCount;
      const dataArray = new Uint8Array(bufferLength);
      analyser.getByteFrequencyData(dataArray);

      const numBars = 36;
      const barWidth = canvas.width / numBars;
      let x = 0;

      for (let i = 0; i < numBars; i++) {
        const value = dataArray[i * 2] || 8;
        const barHeight = Math.max(3, (value / 255) * canvas.height * 0.85);
        const y = (canvas.height - barHeight) / 2;

        ctx.fillStyle = '#f43f5e';
        ctx.beginPath();
        ctx.roundRect(x + 1, y, Math.max(2, barWidth - 3), barHeight, 2);
        ctx.fill();

        x += barWidth;
      }
    };

    draw();

    return () => {
      if (animFrameRef.current) {
        cancelAnimationFrame(animFrameRef.current);
      }
    };
  }, [isRecording, analyser]);

  return (
    <div className="voice-visualizer-capsule">
      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
        <span style={{ width: '6px', height: '6px', borderRadius: '50%', background: '#f43f5e', animation: 'pulseLiveMic 1s infinite' }} />
        <span style={{ fontSize: '0.72rem', fontFamily: 'var(--font-mono)', color: '#f43f5e', fontWeight: 500 }}>
          STREAMING AUDIO
        </span>
      </div>
      <canvas ref={canvasRef} className="voice-canvas-stream" width={340} height={28} />
      <span style={{ fontSize: '0.7rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>
        Click mic or send to transcribe
      </span>
    </div>
  );
}
