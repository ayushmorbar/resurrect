'use client';

import { useState } from 'react';
import { Terminal, CheckCircle2, XCircle, Loader2, FileCode2, GitPullRequest } from 'lucide-react';

type Status = 'idle' | 'loading' | 'fixed' | 'failed';

export default function ResurrectDashboard() {
  const [repoUrl, setRepoUrl] = useState('');
  const [status, setStatus] = useState<Status>('idle');
  const [logs, setLogs] = useState<string[]>([]);
  const [filesChanged, setFilesChanged] = useState<string[]>([]);
  const [prUrl, setPrUrl] = useState<string | null>(null);

  const handleHealRepo = async () => {
    if (!repoUrl.trim()) {
      setLogs(['ERROR: Repository URL is required']);
      return;
    }

    setStatus('loading');
    setLogs(['> Initializing healing process...', '> Connecting to repair engine...', '> Deploying autonomous agents...']);
    setFilesChanged([]);
    setPrUrl(null);

    try {
      const response = await fetch('http://127.0.0.1:8000/heal', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ repo_url: repoUrl }),
      });

      const data = await response.json();

      if (response.ok) {
        setStatus('fixed');
        setLogs([
          ...logs,
          '> Repository cloned successfully',
          '> Running diagnostics...',
          '> Applying automated fixes...',
          '> All repairs complete ✓',
          `> Modified ${data.files_changed?.length || 0} file(s)`,
        ]);
        setFilesChanged(data.files_changed || []);
        
        // Extract PR URL if available
        if (data.pr_info?.pr_url) {
          setPrUrl(data.pr_info.pr_url);
          setLogs((prevLogs) => [...prevLogs, `> Pull Request created: ${data.pr_info.pr_url}`]);
        }
      } else {
        setStatus('failed');
        setLogs([
          ...logs,
          '> ERROR: Healing process failed',
          `> ${data.error || 'Unknown error occurred'}`,
        ]);
      }
    } catch (error) {
      setStatus('failed');
      setLogs([
        ...logs,
        '> ERROR: Connection to repair engine failed',
        `> ${error instanceof Error ? error.message : 'Network error'}`,
      ]);
    }
  };

  return (
    <div className="min-h-screen bg-slate-900 text-emerald-400 font-mono p-8">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <header className="mb-12 flex items-center gap-4 border-b border-emerald-500/30 pb-6">
          <Terminal className="w-12 h-12 text-emerald-400 animate-pulse" />
          <h1 className="text-4xl font-bold tracking-wider">
            RESURRECT <span className="text-emerald-500">//</span>{' '}
            <span className="text-slate-500">ENGINE</span>
          </h1>
        </header>

        {/* Input Section */}
        <div className="mb-8 space-y-4">
          <label htmlFor="repo-url" className="block text-sm uppercase tracking-wide text-emerald-500">
            Repository URL
          </label>
          <div className="flex gap-4">
            <input
              id="repo-url"
              type="text"
              value={repoUrl}
              onChange={(e) => setRepoUrl(e.target.value)}
              placeholder="https://github.com/username/repo.git"
              disabled={status === 'loading'}
              className="flex-1 bg-slate-800 border border-emerald-500/30 rounded-lg px-6 py-4 text-emerald-400 placeholder-slate-600 focus:outline-none focus:border-emerald-500 focus:ring-2 focus:ring-emerald-500/20 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
            />
            <button
              onClick={handleHealRepo}
              disabled={status === 'loading' || !repoUrl.trim()}
              className="bg-emerald-500 hover:bg-emerald-600 disabled:bg-slate-700 disabled:text-slate-500 text-slate-900 font-bold px-8 py-4 rounded-lg uppercase tracking-wider transition-all flex items-center gap-2 shadow-lg shadow-emerald-500/20 disabled:shadow-none"
            >
              {status === 'loading' ? (
                <>
                  <Loader2 className="w-5 h-5 animate-spin" />
                  INITIALIZING AGENTS...
                </>
              ) : (
                <>
                  <Terminal className="w-5 h-5" />
                  HEAL REPO
                </>
              )}
            </button>
          </div>
        </div>

        {/* Log Terminal */}
        {logs.length > 0 && (
          <div className="mb-8 bg-black border border-emerald-500/30 rounded-lg p-6 shadow-2xl shadow-emerald-500/10">
            <div className="flex items-center gap-2 mb-4 pb-2 border-b border-emerald-500/20">
              <Terminal className="w-4 h-4" />
              <span className="text-xs uppercase tracking-wider text-emerald-500">System Logs</span>
            </div>
            <div className="space-y-1 max-h-96 overflow-y-auto">
              {logs.map((log, index) => (
                <div
                  key={index}
                  className={`text-sm ${
                    log.includes('ERROR')
                      ? 'text-red-400'
                      : log.includes('✓')
                      ? 'text-emerald-400'
                      : 'text-slate-400'
                  }`}
                >
                  {log}
                </div>
              ))}
              {status === 'loading' && (
                <div className="flex items-center gap-2 text-emerald-400 animate-pulse">
                  <span className="inline-block w-2 h-4 bg-emerald-400"></span>
                  <span className="text-sm">Processing...</span>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Result Card */}
        {status === 'fixed' && (
          <div className="bg-gradient-to-br from-emerald-900/30 to-emerald-950/30 border border-emerald-500 rounded-lg p-8 shadow-2xl shadow-emerald-500/20 animate-in fade-in slide-in-from-bottom-4 duration-500">
            <div className="flex items-center gap-3 mb-6">
              <CheckCircle2 className="w-8 h-8 text-emerald-400" />
              <h2 className="text-2xl font-bold text-emerald-400 uppercase tracking-wide">
                SUCCESS: REPAIR COMPLETE
              </h2>
            </div>
            
            {filesChanged.length > 0 && (
              <div className="mb-6">
                <h3 className="text-sm uppercase tracking-wider text-emerald-500 mb-4 flex items-center gap-2">
                  <FileCode2 className="w-4 h-4" />
                  Files Modified ({filesChanged.length})
                </h3>
                <ul className="space-y-2">
                  {filesChanged.map((file, index) => (
                    <li
                      key={index}
                      className="flex items-center gap-2 text-sm bg-black/40 border border-emerald-500/20 rounded px-4 py-2 hover:border-emerald-500/40 transition-colors"
                    >
                      <span className="text-emerald-500">→</span>
                      <span className="text-slate-300">{file}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
            
            {/* Pull Request CTA */}
            {prUrl && (
              <div className="pt-6 border-t border-emerald-500/20">
                <a
                  href={prUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center justify-center gap-3 w-full bg-purple-600 hover:bg-purple-500 text-white font-bold px-8 py-5 rounded-lg uppercase tracking-wider transition-all shadow-2xl shadow-purple-500/40 hover:shadow-purple-500/60 hover:scale-[1.02] active:scale-[0.98]"
                >
                  <GitPullRequest className="w-6 h-6" />
                  <span className="text-lg">Open Pull Request</span>
                </a>
              </div>
            )}
          </div>
        )}

        {status === 'failed' && (
          <div className="bg-gradient-to-br from-red-900/30 to-red-950/30 border border-red-500 rounded-lg p-8 shadow-2xl shadow-red-500/20">
            <div className="flex items-center gap-3">
              <XCircle className="w-8 h-8 text-red-400" />
              <h2 className="text-2xl font-bold text-red-400 uppercase tracking-wide">
                REPAIR FAILED
              </h2>
            </div>
            <p className="mt-4 text-sm text-slate-400">
              Check system logs above for details.
            </p>
          </div>
        )}

        {/* Footer Status Bar */}
        <div className="mt-12 pt-6 border-t border-emerald-500/30 flex items-center justify-between text-xs text-slate-500 uppercase tracking-wider">
          <div className="flex items-center gap-2">
            <div className={`w-2 h-2 rounded-full ${
              status === 'loading' ? 'bg-yellow-400 animate-pulse' :
              status === 'fixed' ? 'bg-emerald-400' :
              status === 'failed' ? 'bg-red-400' :
              'bg-slate-600'
            }`}></div>
            <span>
              {status === 'idle' && 'SYSTEM READY'}
              {status === 'loading' && 'PROCESSING...'}
              {status === 'fixed' && 'REPAIR COMPLETE'}
              {status === 'failed' && 'ERROR DETECTED'}
            </span>
          </div>
          <span>AUTONOMOUS REPAIR ENGINE</span>
        </div>
      </div>
    </div>
  );
}
