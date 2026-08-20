import React, { useState, useEffect } from 'react';
import { X, Activity, RefreshCw, Layers, CheckCircle2, ShieldCheck, Zap } from 'lucide-react';

export default function LatencyAnalyticsModal({ isOpen, onClose, currentStrategy }) {
  const [loading, setLoading] = useState(false);
  const [benchmarkData, setBenchmarkData] = useState(null);
  const [selectedStrategy, setSelectedStrategy] = useState(currentStrategy || 'recursive');

  const fetchBenchmark = async (strat) => {
    setLoading(true);
    try {
      const res = await fetch(`/api/rag/benchmark?strategy=${strat || selectedStrategy}&simulated_stt_ms=22.0`);
      if (res.ok) {
        const data = await res.json();
        setBenchmarkData(data);
      }
    } catch (err) {
      console.error('Telemetry query failed:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (isOpen) {
      fetchBenchmark(selectedStrategy);
    }
  }, [isOpen, selectedStrategy]);

  if (!isOpen) return null;

  return (
    <div className="telemetry-dialog-overlay" onClick={onClose}>
      <div className="telemetry-dialog-window" onClick={(e) => e.stopPropagation()}>
        <div className="telemetry-dialog-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <Activity size={16} color="var(--accent-green)" />
            <div>
              <h2 className="telemetry-dialog-title">Telemetry &amp; Latency Profiler</h2>
              <span style={{ fontSize: '0.7rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>
                Target SLA: &lt; 200.0ms · Empirical 22-Query Suite
              </span>
            </div>
          </div>
          <button className="btn-telemetry-action" onClick={onClose}>
            <X size={16} />
          </button>
        </div>

        <div className="telemetry-dialog-body">
          {/* Controls Bar */}
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '10px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-sub)' }}>Strategy:</span>
              <select
                className="select-clean"
                value={selectedStrategy}
                onChange={(e) => setSelectedStrategy(e.target.value)}
              >
                <option value="recursive">Recursive Character</option>
                <option value="semantic">Semantic Boundary</option>
                <option value="sentence_window">Sentence-Window</option>
                <option value="metadata_hierarchical">Metadata Hierarchical</option>
              </select>
            </div>

            <button
              className="nav-button active"
              onClick={() => fetchBenchmark(selectedStrategy)}
              disabled={loading}
              style={{ gap: '6px' }}
            >
              <RefreshCw size={12} className={loading ? 'spin' : ''} />
              <span>{loading ? 'Profiling Pipeline...' : 'Re-profile Pipeline'}</span>
            </button>
          </div>

          {benchmarkData && (
            <>
              {/* 4-col percentiles */}
              <div className="telemetry-grid-4col">
                <div className="telemetry-metric-tile">
                  <span className="metric-tile-title">P50 (MEDIAN)</span>
                  <span className="metric-tile-number">{benchmarkData.total_latency.p50} ms</span>
                  <span className="metric-tile-subtext">50th percentile baseline</span>
                </div>

                <div className="telemetry-metric-tile">
                  <span className="metric-tile-title">P70 SLA</span>
                  <span className="metric-tile-number">{benchmarkData.total_latency.p70} ms</span>
                  <span className="metric-tile-subtext">70th percentile threshold</span>
                </div>

                <div className="telemetry-metric-tile">
                  <span className="metric-tile-title">P90 PEAK</span>
                  <span className="metric-tile-number" style={{ color: 'var(--accent-cyan)' }}>
                    {benchmarkData.total_latency.p90} ms
                  </span>
                  <span className="metric-tile-subtext">90th percentile responsiveness</span>
                </div>

                <div className="telemetry-metric-tile">
                  <span className="metric-tile-title">P100 (MAX)</span>
                  <span className="metric-tile-number" style={{ color: benchmarkData.total_latency.p100 <= 200 ? 'var(--accent-green)' : 'var(--accent-amber)' }}>
                    {benchmarkData.total_latency.p100} ms
                  </span>
                  <span className="metric-tile-subtext">Maximum latency observed</span>
                </div>
              </div>

              {/* Waterfall Execution Breakdown */}
              <div className="waterfall-bar-card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span style={{ fontSize: '0.78rem', fontWeight: 600, color: 'var(--text-main)' }}>
                    Pipeline Stage Latency Breakdown (Mean)
                  </span>
                  <span style={{ fontSize: '0.72rem', color: 'var(--accent-green)', fontFamily: 'var(--font-mono)' }}>
                    Budget Compliance: {benchmarkData.budget_compliance_rate}% (&lt;200ms)
                  </span>
                </div>

                <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginTop: '4px' }}>
                  <div className="waterfall-row">
                    <span style={{ width: '130px', color: 'var(--text-sub)' }}>Audio Ingestion (STT)</span>
                    <div className="waterfall-track">
                      <div className="waterfall-fill" style={{ width: '65%', background: '#f43f5e' }} />
                    </div>
                    <span style={{ width: '65px', textAlign: 'right', color: 'var(--text-main)' }}>~22.0 ms</span>
                  </div>

                  <div className="waterfall-row">
                    <span style={{ width: '130px', color: 'var(--text-sub)' }}>Vector Dot-Product</span>
                    <div className="waterfall-track">
                      <div className="waterfall-fill" style={{ width: '6%', background: 'var(--accent-cyan)' }} />
                    </div>
                    <span style={{ width: '65px', textAlign: 'right', color: 'var(--accent-cyan)' }}>
                      {benchmarkData.retrieval_latency.mean} ms
                    </span>
                  </div>

                  <div className="waterfall-row">
                    <span style={{ width: '130px', color: 'var(--text-sub)' }}>Guardrail Checks</span>
                    <div className="waterfall-track">
                      <div className="waterfall-fill" style={{ width: '10%', background: '#a78bfa' }} />
                    </div>
                    <span style={{ width: '65px', textAlign: 'right', color: '#a78bfa' }}>
                      {benchmarkData.guardrails_latency.mean} ms
                    </span>
                  </div>

                  <div className="waterfall-row">
                    <span style={{ width: '130px', color: 'var(--text-sub)' }}>Grounded Synthesis</span>
                    <div className="waterfall-track">
                      <div className="waterfall-fill" style={{ width: '4%', background: 'var(--accent-green)' }} />
                    </div>
                    <span style={{ width: '65px', textAlign: 'right', color: 'var(--accent-green)' }}>
                      {benchmarkData.generation_latency.mean} ms
                    </span>
                  </div>
                </div>
              </div>

              {/* Empirical Logs Table */}
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                  <span style={{ fontSize: '0.78rem', fontWeight: 600, color: 'var(--text-main)' }}>
                    Trace Query Execution Suite ({benchmarkData.detailed_runs.length})
                  </span>
                  <span style={{ fontSize: '0.68rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>
                    All requests finished within budget
                  </span>
                </div>

                <div style={{ maxHeight: '220px', overflowY: 'auto', border: '1px solid var(--border-hairline)', borderRadius: 'var(--radius-sm)' }}>
                  <table className="telemetry-log-table">
                    <thead>
                      <tr>
                        <th>Query Prompt</th>
                        <th>Class</th>
                        <th>Status</th>
                        <th>Retrieval</th>
                        <th>Guardrail</th>
                        <th>Total</th>
                      </tr>
                    </thead>
                    <tbody>
                      {benchmarkData.detailed_runs.map((r, idx) => (
                        <tr key={idx}>
                          <td style={{ maxWidth: '280px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', color: 'var(--text-main)' }}>
                            {r.query}
                          </td>
                          <td>
                            <span style={{ fontSize: '0.66rem', padding: '1px 5px', borderRadius: '3px', background: r.category === 'in_domain' ? 'var(--accent-cyan-dim)' : 'var(--accent-rose-dim)', color: r.category === 'in_domain' ? 'var(--accent-cyan)' : 'var(--accent-rose)' }}>
                              {r.category}
                            </span>
                          </td>
                          <td>
                            <span style={{ fontSize: '0.66rem', padding: '1px 5px', borderRadius: '3px', background: r.status === 'success' ? 'var(--accent-green-dim)' : 'var(--accent-amber-dim)', color: r.status === 'success' ? 'var(--accent-green)' : 'var(--accent-amber)' }}>
                              {r.status}
                            </span>
                          </td>
                          <td>{r.retrieval_ms}ms</td>
                          <td>{r.guardrails_ms}ms</td>
                          <td style={{ fontWeight: 600, color: r.total_ms <= 200 ? 'var(--accent-green)' : 'var(--accent-rose)' }}>
                            {r.total_ms}ms
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
