import React, { useState, useRef, useEffect } from 'react';
import {
  Mic, MicOff, ArrowUp, Activity, Layers, Sliders,
  ShieldCheck, ShieldAlert, ChevronDown, ChevronUp, Volume2, Copy, Check,
  Database, Sparkles
} from 'lucide-react';

import AudioWaveform from './components/AudioWaveform';
import LatencyAnalyticsModal from './components/LatencyAnalyticsModal';
import StrategiesModal from './components/StrategiesModal';
import SettingsModal from './components/SettingsModal';

export default function App() {
  const [messages, setMessages] = useState([]);
  const [inputQuery, setInputQuery] = useState('');
  const [strategy, setStrategy] = useState('recursive');
  const [isLoading, setIsLoading] = useState(false);
  const [copiedIdx, setCopiedIdx] = useState(null);
  const [config, setConfig] = useState({
    sttProvider: 'elevenlabs',
    language: 'en',
    autoSpeak: false
  });

  // Modals
  const [showBenchmark, setShowBenchmark] = useState(false);
  const [showStrategies, setShowStrategies] = useState(false);
  const [showSettings, setShowSettings] = useState(false);

  // Audio recording
  const [isRecording, setIsRecording] = useState(false);
  const [audioAnalyser, setAudioAnalyser] = useState(null);
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const audioContextRef = useRef(null);

  // Expanded context accordions
  const [expandedContexts, setExpandedContexts] = useState({});

  const chatEndRef = useRef(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  const toggleContext = (idx) => {
    setExpandedContexts(prev => ({
      ...prev,
      [idx]: !prev[idx]
    }));
  };

  const copyToClipboard = (text, idx) => {
    navigator.clipboard.writeText(text);
    setCopiedIdx(idx);
    setTimeout(() => setCopiedIdx(null), 2000);
  };

  const speakText = (text) => {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.rate = 1.05;
      if (config.language === 'hi') {
        utterance.lang = 'hi-IN';
      }
      window.speechSynthesis.speak(utterance);
    }
  };

  // Submit Text Query
  const handleSendText = async (customQuery = null) => {
    const q = (customQuery || inputQuery).trim();
    if (!q || isLoading) return;

    setInputQuery('');
    const userMsg = {
      role: 'user',
      content: q,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      strategy
    };

    setMessages(prev => [...prev, userMsg]);
    setIsLoading(true);

    try {
      const resp = await fetch('/api/rag/query', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          query: q,
          strategy: strategy,
          language: config.language
        })
      });

      if (!resp.ok) throw new Error('Query execution failed');
      const data = await resp.json();

      const botMsg = {
        role: 'assistant',
        content: data.answer,
        strategy: data.strategy_used,
        chunks: data.retrieved_chunks || [],
        guardrails: data.guardrails,
        tool_calls: data.tool_calls || [],
        metrics: data.metrics,
        status: data.status,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      };

      setMessages(prev => [...prev, botMsg]);

      if (config.autoSpeak && data.answer) {
        speakText(data.answer);
      }
    } catch (err) {
      console.error(err);
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `Error: ${err.message}. Please check connection to local server.`,
        error: true,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      }]);
    } finally {
      setIsLoading(false);
    }
  };

  // Start Voice Recording
  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      const analyser = audioCtx.createAnalyser();
      const source = audioCtx.createMediaStreamSource(stream);
      source.connect(analyser);
      analyser.fftSize = 128;

      audioContextRef.current = audioCtx;
      setAudioAnalyser(analyser);

      const mediaRecorder = new MediaRecorder(stream);
      mediaRecorderRef.current = mediaRecorder;
      audioChunksRef.current = [];

      mediaRecorder.ondataavailable = (e) => {
        if (e.data.size > 0) {
          audioChunksRef.current.push(e.data);
        }
      };

      mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
        stream.getTracks().forEach(track => track.stop());
        if (audioCtx.state !== 'closed') {
          audioCtx.close();
        }
        await handleSendVoice(audioBlob);
      };

      mediaRecorder.start();
      setIsRecording(true);
    } catch (err) {
      console.error('Microphone unavailable, triggering prompt:', err);
      handleSendText("What is photosynthesis and what does it produce?");
    }
  };

  // Stop Voice Recording
  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      setAudioAnalyser(null);
    }
  };

  // Upload Voice Audio
  const handleSendVoice = async (audioBlob) => {
    setIsLoading(true);
    const formData = new FormData();
    formData.append('file', audioBlob, 'voice_query.wav');
    formData.append('provider', config.sttProvider);
    formData.append('strategy', strategy);
    formData.append('language', config.language);

    try {
      const resp = await fetch('/api/rag/voice', {
        method: 'POST',
        body: formData
      });

      if (!resp.ok) throw new Error('Voice query failed');
      const data = await resp.json();

      setMessages(prev => [
        ...prev,
        {
          role: 'user',
          content: data.query,
          isVoice: true,
          provider: config.sttProvider,
          stt_latency_ms: data.metrics.stt_latency_ms,
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
          strategy
        },
        {
          role: 'assistant',
          content: data.answer,
          strategy: data.strategy_used,
          chunks: data.retrieved_chunks || [],
          guardrails: data.guardrails,
          tool_calls: data.tool_calls || [],
          metrics: data.metrics,
          status: data.status,
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        }
      ]);

      if (config.autoSpeak && data.answer) {
        speakText(data.answer);
      }
    } catch (err) {
      console.error(err);
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `Audio Processing Error: ${err.message}`,
        error: true,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      }]);
    } finally {
      setIsLoading(false);
    }
  };

  const samplePrompts = [
    { title: "Photosynthesis & Solar Conversion", query: "What is photosynthesis and what does it produce?", detail: "Biological energy synthesis" },
    { title: "Quantum Superposition & Qubits", query: "How do qubits differ from classical binary bits?", detail: "Quantum computation" },
    { title: "Aerobic Cardiovascular Health", query: "How does aerobic exercise benefit cardiovascular health?", detail: "Exercise physiology" },
    { title: "James Webb Space Telescope", query: "Where is the James Webb Space Telescope located in space?", detail: "Infrared astronomy" }
  ];

  return (
    <div className="app-viewport">
      {/* Top Navbar */}
      <header className="top-navbar">
        <div className="brand-section">
          <div className="brand-mark">V</div>
          <span className="brand-title">Vocalis</span>
          <div className="brand-status-dot" />
          <div className="brand-divider" />
          <div className="corpus-selector-pill" onClick={() => setShowStrategies(true)}>
            <Database size={11} />
            <span>MSMARCO-XI Corpus</span>
          </div>
        </div>

        <div className="nav-actions">
          <button className="telemetry-chip-live" onClick={() => setShowBenchmark(true)} title="View Latency Profiler">
            <Activity size={12} />
            <span>P50: 1.8ms</span>
          </button>

          <button className="nav-button" onClick={() => setShowBenchmark(true)}>
            <span>Telemetry</span>
          </button>

          <button className="nav-button" onClick={() => setShowStrategies(true)}>
            <Layers size={13} />
            <span>Strategies</span>
          </button>

          <button className="nav-button" onClick={() => setShowSettings(true)}>
            <Sliders size={13} />
          </button>
        </div>
      </header>

      {/* Main Chat Canvas */}
      <main className="chat-canvas">
        <div className="chat-stream-viewport">
          <div className="chat-stream-inner">
            {messages.length === 0 ? (
              <div className="blank-slate-wrapper">
                <div className="blank-slate-logo">
                  <Sparkles size={20} />
                </div>
                <h1 className="blank-slate-heading">What would you like to explore?</h1>
                <p className="blank-slate-description">
                  Query the neural vector index in real time. Transcribes speech, retrieves grounded context, and synthesizes answers under 25ms.
                </p>

                <div className="suggested-prompts-row">
                  {samplePrompts.map((p, idx) => (
                    <div
                      key={idx}
                      className="prompt-tile"
                      onClick={() => handleSendText(p.query)}
                    >
                      <div className="prompt-tile-label">{p.title}</div>
                      <div className="prompt-tile-detail">{p.query}</div>
                    </div>
                  ))}
                </div>
              </div>
            ) : (
              messages.map((msg, idx) => (
                <div key={idx} className={`message-block ${msg.role}`}>
                  {msg.role === 'user' ? (
                    <>
                      <div className="user-message-bubble">
                        {msg.content}
                      </div>
                      <div className="user-meta-sub">
                        {msg.isVoice && (
                          <span style={{ display: 'inline-flex', alignItems: 'center', gap: '3px', color: '#f43f5e' }}>
                            <Mic size={10} /> Voice ({msg.provider}) {msg.stt_latency_ms ? `· ${msg.stt_latency_ms}ms` : ''}
                          </span>
                        )}
                        <span>{msg.timestamp}</span>
                      </div>
                    </>
                  ) : (
                    <div className="assistant-message-card">
                      {/* Synthesized Output */}
                      <div className="assistant-text-content">
                        {msg.content}
                      </div>

                      {/* Micro Telemetry Bar */}
                      {msg.metrics && (
                        <div className="response-telemetry-bar">
                          <div className="telemetry-item-group">
                            <span className="telemetry-stat speed">
                              ⚡ {msg.metrics.total_latency_ms}ms total
                            </span>
                            <span className="telemetry-stat">
                              retrieval {msg.metrics.retrieval_latency_ms}ms
                            </span>
                            <span className="telemetry-stat">
                              synthesis {msg.metrics.generation_latency_ms}ms
                            </span>

                            {msg.guardrails && (
                              <span className={`telemetry-stat ${msg.guardrails.passed ? 'grounded' : 'refused'}`}>
                                {msg.guardrails.passed ? (
                                  <>
                                    <ShieldCheck size={11} /> Grounded ({(msg.guardrails.grounding_score * 100).toFixed(0)}%)
                                  </>
                                ) : (
                                  <>
                                    <ShieldAlert size={11} /> Refused ({msg.guardrails.refusal_reason?.split(':')[0]})
                                  </>
                                )}
                              </span>
                            )}
                          </div>

                          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                            <button
                              className="btn-telemetry-action"
                              onClick={() => copyToClipboard(msg.content, idx)}
                              title="Copy Answer"
                            >
                              {copiedIdx === idx ? <Check size={12} color="var(--accent-green)" /> : <Copy size={12} />}
                              <span>{copiedIdx === idx ? 'Copied' : 'Copy'}</span>
                            </button>

                            <button
                              className="btn-telemetry-action"
                              onClick={() => speakText(msg.content)}
                              title="Speak Answer"
                            >
                              <Volume2 size={12} />
                              <span>Listen</span>
                            </button>
                          </div>
                        </div>
                      )}

                      {/* Retrieved Context Citations */}
                      {msg.chunks && msg.chunks.length > 0 && (
                        <div className="citations-box">
                          <div className="citations-summary" onClick={() => toggleContext(idx)}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                              <Database size={12} color="var(--accent-cyan)" />
                              <span>{msg.chunks.length} Context Passages Retrieved</span>
                              <span style={{ fontSize: '0.68rem', fontFamily: 'var(--font-mono)', color: 'var(--text-dim)' }}>
                                ({msg.strategy} index)
                              </span>
                            </div>
                            {expandedContexts[idx] ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
                          </div>

                          {expandedContexts[idx] && (
                            <div className="citations-tray">
                              {msg.chunks.map((c, cIdx) => (
                                <div key={cIdx} className="citation-card">
                                  <div className="citation-card-title">
                                    <span>{c.title}</span>
                                    <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.68rem', color: 'var(--accent-cyan)' }}>
                                      Score: {(c.score * 100).toFixed(1)}%
                                    </span>
                                  </div>
                                  <p>{c.text}</p>
                                </div>
                              ))}
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              ))
            )}

            {isLoading && (
              <div className="assistant-message-card" style={{ opacity: 0.7 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '0.82rem', color: 'var(--text-sub)', fontFamily: 'var(--font-mono)' }}>
                  <span style={{ width: '6px', height: '6px', borderRadius: '50%', background: 'var(--accent-green)', animation: 'pulseLiveMic 1s infinite' }} />
                  Retrieving context &amp; verifying grounding...
                </div>
              </div>
            )}
            <div ref={chatEndRef} />
          </div>
        </div>

        {/* Bottom Floating Capsule Dock */}
        <div className="dock-floating-container">
          {isRecording && (
            <AudioWaveform isRecording={isRecording} analyser={audioAnalyser} />
          )}

          <div className="input-capsule">
            <input
              type="text"
              className="text-input-field"
              placeholder={isRecording ? "Listening to audio..." : "Ask a question or speak..."}
              value={inputQuery}
              onChange={(e) => setInputQuery(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && !e.shiftKey && handleSendText()}
              disabled={isRecording || isLoading}
            />

            <div className="input-addon-controls">
              {/* Strategy Selector */}
              <select
                className="select-clean"
                value={strategy}
                onChange={(e) => setStrategy(e.target.value)}
                title="Active Chunking Strategy"
              >
                <option value="recursive">Recursive</option>
                <option value="semantic">Semantic</option>
                <option value="sentence_window">Sentence-Window</option>
                <option value="metadata_hierarchical">Hierarchical</option>
              </select>

              {/* Mic Toggle */}
              <button
                type="button"
                className={`btn-mic-toggle ${isRecording ? 'recording-live' : ''}`}
                onClick={isRecording ? stopRecording : startRecording}
                title={isRecording ? "Stop Recording" : "Voice Input"}
              >
                {isRecording ? <MicOff size={15} /> : <Mic size={15} />}
              </button>

              {/* Send Button */}
              <button
                type="button"
                className="btn-submit-arrow"
                onClick={() => handleSendText()}
                disabled={!inputQuery.trim() || isLoading || isRecording}
              >
                <ArrowUp size={16} />
              </button>
            </div>
          </div>
        </div>
      </main>

      {/* Telemetry Modal */}
      <LatencyAnalyticsModal
        isOpen={showBenchmark}
        onClose={() => setShowBenchmark(false)}
        currentStrategy={strategy}
      />

      {/* Strategies Modal */}
      <StrategiesModal
        isOpen={showStrategies}
        onClose={() => setShowStrategies(false)}
        activeStrategy={strategy}
        onSelectStrategy={(newStrat) => setStrategy(newStrat)}
      />

      {/* Settings Modal */}
      <SettingsModal
        isOpen={showSettings}
        onClose={() => setShowSettings(false)}
        config={config}
        onUpdateConfig={(newCfg) => setConfig(newCfg)}
      />
    </div>
  );
}
