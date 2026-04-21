"use client";

import { useEffect, useState } from "react";
import { StateResult, StreamResponse } from "@/lib/types";
import { fetchStateStream } from "@/lib/api";
import { StateIndicator } from "@/components/StateIndicator";
import { CausalityTimeline } from "@/components/CausalityTimeline";
import { EvidencePanel } from "@/components/EvidencePanel";
import { RefreshCw, LayoutDashboard } from "lucide-react";

export default function Home() {
  const [data, setData] = useState<StateResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [lastUpdated, setLastUpdated] = useState<string | null>(null);
  const [mode, setMode] = useState<string>("unknown");

  const fetchData = async () => {
    setLoading(true);
    setError(null);
    try {
      const res: StreamResponse = await fetchStateStream();
      setData(res.data);
      setMode(res.mode);
      setLastUpdated(new Date().toISOString());
    } catch (err: any) {
      setError(err.message || "Failed to fetch state");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    // Poll every 30 seconds for specific demo updates
    const interval = setInterval(fetchData, 30000);
    return () => clearInterval(interval);
  }, []);

  return (
    <main className="min-h-screen bg-slate-950 text-slate-200 font-sans selection:bg-indigo-500/30">
      {/* Header */}
      <header className="border-b border-slate-800 bg-slate-950/80 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-indigo-500 flex items-center justify-center text-white font-bold shadow-lg shadow-indigo-500/20">
              <LayoutDashboard className="w-5 h-5" />
            </div>
            <h1 className="text-lg font-semibold tracking-tight text-white">
              OSF <span className="text-slate-500">Operational Console</span>
            </h1>
          </div>
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-slate-900 border border-slate-800 text-xs text-slate-400">
              <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
              Mode: <span className="font-mono text-indigo-400 uppercase">{mode}</span>
            </div>
            <button
              onClick={fetchData}
              disabled={loading}
              className="p-2 text-slate-400 hover:text-white hover:bg-slate-800 rounded-md transition-colors disabled:opacity-50"
              title="Refresh State"
            >
              <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
            </button>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-6 py-10 space-y-10">
        {error && (
          <div className="p-4 bg-rose-500/10 border border-rose-500/20 text-rose-400 rounded-lg">
            Error: {error}
          </div>
        )}

        {!data && !error && loading && (
          <div className="text-center text-slate-500 py-20">Loading operational state...</div>
        )}

        {data && (
          <>
            {/* Top Section: Logic & State */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
              {/* Main State Indicator */}
              <div className="lg:col-span-1">
                <StateIndicator state={data.state} since={data.evaluated_at} />

                {data.reason && data.reason.length > 0 && (
                  <div className="mt-6 p-4 rounded-lg bg-slate-900/50 border border-slate-800">
                    <h3 className="text-sm font-semibold text-slate-300 mb-2">Analysis</h3>
                    <ul className="space-y-2">
                      {data.reason.map((r, i) => (
                        <li key={i} className="text-sm text-slate-400 pl-3 border-l-2 border-slate-700">
                          {r}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>

              {/* Causality Timeline */}
              <div className="lg:col-span-2">
                <div className="mb-6 flex items-center justify-between">
                  <h2 className="text-xl font-bold text-white">Causality Timeline</h2>
                  <span className="text-xs text-slate-500">Sorted by Backend</span>
                </div>
                <CausalityTimeline signals={data.evidence} />
              </div>
            </div>

            {/* Bottom Section: Detailed Evidence */}
            <div className="pt-8 border-t border-slate-800">
              <h2 className="text-xl font-bold text-white mb-6">Evidence Details</h2>
              <EvidencePanel evidence={data.evidence} />
            </div>
          </>
        )}
      </div>
    </main>
  );
}
