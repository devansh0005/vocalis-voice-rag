import React, { useState, useEffect } from 'react';
import { X, Layers, Cpu, Split, FileText, CheckCircle2 } from 'lucide-react';

export default function StrategiesModal({ isOpen, onClose, activeStrategy, onSelectStrategy }) {
  const [strategies, setStrategies] = useState([]);

  useEffect(() => {
    if (isOpen) {
      fetch('/api/rag/strategies')
        .then((res) => res.json())
        .then((data) => setStrategies(data.strategies || []))
        .catch((err) => console.error(err));
    }
  }, [isOpen]);

  if (!isOpen) return null;

  const getGlyph = (id) => {
    switch (id) {
      case 'recursive': return <Split size={16} color="var(--accent-cyan)" />;
      case 'semantic': return <Cpu size={16} color="var(--accent-green)" />;
      case 'sentence_window': return <Layers size={16} color="#a78bfa" />;
      case 'metadata_hierarchical': return <FileText size={16} color="var(--accent-amber)" />;
      default: return <Layers size={16} color="var(--accent-cyan)" />;
    }
  };

  return (
    <div className="telemetry-dialog-overlay" onClick={onClose}>
      <div className="telemetry-dialog-window" onClick={(e) => e.stopPropagation()} style={{ maxWidth: '680px' }}>
        <div className="telemetry-dialog-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <Layers size={16} color="var(--accent-cyan)" />
            <div>
              <h2 className="telemetry-dialog-title">Chunking &amp; Indexing Strategy</h2>
              <span style={{ fontSize: '0.7rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>
                Multi-strategy vector partition engine on MSMARCO-XI
              </span>
            </div>
          </div>
          <button className="btn-telemetry-action" onClick={onClose}>
            <X size={16} />
          </button>
        </div>

        <div className="telemetry-dialog-body" style={{ gap: '10px' }}>
          {strategies.map((strat) => {
            const isSelected = activeStrategy === strat.id;
            return (
              <div
                key={strat.id}
                onClick={() => {
                  onSelectStrategy(strat.id);
                  onClose();
                }}
                style={{
                  background: isSelected ? 'var(--bg-surface-3)' : 'var(--bg-surface-1)',
                  border: isSelected ? '1px solid var(--border-focus)' : '1px solid var(--border-hairline)',
                  borderRadius: 'var(--radius-md)',
                  padding: '14px 16px',
                  cursor: 'pointer',
                  transition: 'all var(--transition-fast)',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '6px'
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <div style={{ background: 'var(--bg-surface-2)', padding: '6px', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-hairline)' }}>
                      {getGlyph(strat.id)}
                    </div>
                    <div>
                      <div style={{ fontSize: '0.86rem', fontWeight: 600, color: 'var(--text-main)' }}>
                        {strat.name}
                      </div>
                      <div style={{ fontSize: '0.68rem', fontFamily: 'var(--font-mono)', color: 'var(--text-dim)' }}>
                        Strategy Key: {strat.id}
                      </div>
                    </div>
                  </div>

                  {isSelected && (
                    <span style={{ display: 'flex', alignItems: 'center', gap: '4px', fontSize: '0.72rem', color: 'var(--accent-cyan)', fontWeight: 600 }}>
                      <CheckCircle2 size={13} /> Active
                    </span>
                  )}
                </div>

                <p style={{ fontSize: '0.78rem', color: 'var(--text-sub)', lineHeight: 1.5 }}>
                  {strat.description}
                </p>

                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', marginTop: '2px' }}>
                  {strat.chunk_size && (
                    <span style={{ fontSize: '0.68rem', fontFamily: 'var(--font-mono)', padding: '2px 6px', borderRadius: '4px', background: 'var(--bg-surface-2)', color: 'var(--text-dim)', border: '1px solid var(--border-hairline)' }}>
                      Chunk Size: {strat.chunk_size}c
                    </span>
                  )}
                  {strat.overlap && (
                    <span style={{ fontSize: '0.68rem', fontFamily: 'var(--font-mono)', padding: '2px 6px', borderRadius: '4px', background: 'var(--bg-surface-2)', color: 'var(--text-dim)', border: '1px solid var(--border-hairline)' }}>
                      Overlap: {strat.overlap}c
                    </span>
                  )}
                  {strat.similarity_threshold && (
                    <span style={{ fontSize: '0.68rem', fontFamily: 'var(--font-mono)', padding: '2px 6px', borderRadius: '4px', background: 'var(--bg-surface-2)', color: 'var(--text-dim)', border: '1px solid var(--border-hairline)' }}>
                      Semantic Delta: {strat.similarity_threshold}
                    </span>
                  )}
                  {strat.window_size && (
                    <span style={{ fontSize: '0.68rem', fontFamily: 'var(--font-mono)', padding: '2px 6px', borderRadius: '4px', background: 'var(--bg-surface-2)', color: 'var(--text-dim)', border: '1px solid var(--border-hairline)' }}>
                      Window Scope: ±{strat.window_size}
                    </span>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
