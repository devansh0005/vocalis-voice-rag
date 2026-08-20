import React, { useState } from 'react';
import { X, Sliders, Check } from 'lucide-react';

export default function SettingsModal({ isOpen, onClose, config, onUpdateConfig }) {
  const [sttProvider, setSttProvider] = useState(config.sttProvider || 'elevenlabs');
  const [language, setLanguage] = useState(config.language || 'en');
  const [autoSpeak, setAutoSpeak] = useState(config.autoSpeak || false);

  if (!isOpen) return null;

  const handleSave = () => {
    onUpdateConfig({
      sttProvider,
      language,
      autoSpeak
    });
    onClose();
  };

  return (
    <div className="telemetry-dialog-overlay" onClick={onClose}>
      <div className="telemetry-dialog-window" onClick={(e) => e.stopPropagation()} style={{ maxWidth: '480px' }}>
        <div className="telemetry-dialog-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <Sliders size={16} color="var(--text-sub)" />
            <h2 className="telemetry-dialog-title">Audio &amp; Model Preferences</h2>
          </div>
          <button className="btn-telemetry-action" onClick={onClose}>
            <X size={16} />
          </button>
        </div>

        <div className="telemetry-dialog-body" style={{ gap: '16px' }}>
          {/* STT Selection */}
          <div>
            <label style={{ fontSize: '0.78rem', fontWeight: 600, color: 'var(--text-main)', display: 'block', marginBottom: '8px' }}>
              Speech Recognition Engine
            </label>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px' }}>
              <div
                onClick={() => setSttProvider('elevenlabs')}
                style={{
                  padding: '10px 12px',
                  borderRadius: 'var(--radius-sm)',
                  background: sttProvider === 'elevenlabs' ? 'var(--bg-surface-3)' : 'var(--bg-surface-1)',
                  border: sttProvider === 'elevenlabs' ? '1px solid var(--border-focus)' : '1px solid var(--border-hairline)',
                  cursor: 'pointer',
                  textAlign: 'left',
                  transition: 'all var(--transition-fast)'
                }}
              >
                <div style={{ fontWeight: 600, fontSize: '0.82rem', color: 'var(--text-main)' }}>ElevenLabs</div>
                <div style={{ fontSize: '0.68rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>Scribe STT</div>
              </div>

              <div
                onClick={() => setSttProvider('sarvam')}
                style={{
                  padding: '10px 12px',
                  borderRadius: 'var(--radius-sm)',
                  background: sttProvider === 'sarvam' ? 'var(--bg-surface-3)' : 'var(--bg-surface-1)',
                  border: sttProvider === 'sarvam' ? '1px solid var(--border-focus)' : '1px solid var(--border-hairline)',
                  cursor: 'pointer',
                  textAlign: 'left',
                  transition: 'all var(--transition-fast)'
                }}
              >
                <div style={{ fontWeight: 600, fontSize: '0.82rem', color: 'var(--text-main)' }}>Sarvam AI</div>
                <div style={{ fontSize: '0.68rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>Saaras Multilingual</div>
              </div>
            </div>
          </div>

          {/* Language Selection */}
          <div>
            <label style={{ fontSize: '0.78rem', fontWeight: 600, color: 'var(--text-main)', display: 'block', marginBottom: '8px' }}>
              Corpus Language Filter
            </label>
            <div style={{ display: 'flex', gap: '8px' }}>
              <button
                type="button"
                className={`nav-button ${language === 'en' ? 'active' : ''}`}
                onClick={() => setLanguage('en')}
                style={{ flex: 1, justifyContent: 'center', height: '34px' }}
              >
                English
              </button>
              <button
                type="button"
                className={`nav-button ${language === 'hi' ? 'active' : ''}`}
                onClick={() => setLanguage('hi')}
                style={{ flex: 1, justifyContent: 'center', height: '34px' }}
              >
                Hindi (हिन्दी)
              </button>
            </div>
          </div>

          {/* Auto Audio Playback */}
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '8px 0', borderTop: '1px solid var(--border-hairline)' }}>
            <div>
              <div style={{ fontSize: '0.8rem', fontWeight: 500, color: 'var(--text-main)' }}>Speech Synthesis Playback</div>
              <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)' }}>Automatically speak synthesized answers</div>
            </div>
            <input
              type="checkbox"
              checked={autoSpeak}
              onChange={(e) => setAutoSpeak(e.target.checked)}
              style={{ width: '16px', height: '16px', cursor: 'pointer', accentColor: '#ffffff' }}
            />
          </div>

          {/* Save button */}
          <button
            className="btn-submit-arrow"
            style={{ width: '100%', borderRadius: 'var(--radius-sm)', height: '38px', fontWeight: 600, fontSize: '0.82rem' }}
            onClick={handleSave}
          >
            Apply Configuration
          </button>
        </div>
      </div>
    </div>
  );
}
