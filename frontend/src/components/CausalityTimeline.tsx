import React from "react";
import { Signal, Severity } from "@/lib/types";
import { clsx } from "clsx";
import { Activity, Clock, Server, AlertCircle } from "lucide-react";

interface CausalityTimelineProps {
    signals: Signal[];
}

export function CausalityTimeline({ signals }: CausalityTimelineProps) {
    if (signals.length === 0) {
        return (
            <div className="p-6 text-center text-slate-500 border border-dashed border-slate-700/50 rounded-xl bg-slate-900/50">
                No signals correlated with current state.
            </div>
        );
    }

    return (
        <div className="relative pl-6 border-l-2 border-slate-800 space-y-8">
            {signals.map((signal, index) => {
                const isCritical = signal.severity === Severity.CRITICAL || signal.severity === Severity.HIGH;
                return (
                    <div key={signal.signal_id} className="relative group">
                        {/* Timeline Dot */}
                        <div
                            className={clsx(
                                "absolute -left-[29px] top-1 w-4 h-4 rounded-full border-2 transition-all duration-300 group-hover:scale-125 shadow-[0_0_10px_rgba(0,0,0,0.5)]",
                                {
                                    "bg-rose-500 border-rose-900 shadow-rose-900/50": signal.severity === Severity.CRITICAL,
                                    "bg-orange-500 border-orange-900 shadow-orange-900/50": signal.severity === Severity.HIGH,
                                    "bg-amber-400 border-amber-900 shadow-amber-900/50": signal.severity === Severity.MEDIUM,
                                    "bg-blue-400 border-blue-900 shadow-blue-900/50": signal.severity === Severity.LOW,
                                    "bg-slate-400 border-slate-900 shadow-slate-900/50": signal.severity === Severity.INFO,
                                }
                            )}
                        />

                        {/* Card */}
                        <div className="p-4 bg-slate-900/60 backdrop-blur-md rounded-lg border border-slate-800 hover:border-slate-700 transition-colors shadow-lg">
                            <div className="flex items-center justify-between mb-2">
                                <span
                                    className={clsx(
                                        "px-2 py-0.5 text-xs font-bold rounded uppercase tracking-wider",
                                        {
                                            "bg-rose-500/20 text-rose-300": signal.severity === Severity.CRITICAL,
                                            "bg-orange-500/20 text-orange-300": signal.severity === Severity.HIGH,
                                            "bg-amber-500/20 text-amber-300": signal.severity === Severity.MEDIUM,
                                            "bg-blue-500/20 text-blue-300": signal.severity === Severity.LOW,
                                            "bg-slate-500/20 text-slate-300": signal.severity === Severity.INFO,
                                        }
                                    )}
                                >
                                    {signal.severity}
                                </span>
                                <span className="flex items-center text-xs text-slate-500 font-mono">
                                    <Clock className="w-3 h-3 mr-1" />
                                    {new Date(signal.timestamp).toLocaleTimeString()}
                                </span>
                            </div>

                            <h4 className="text-sm font-semibold text-slate-200 flex items-center gap-2">
                                {signal.signal_type}
                            </h4>
                            <p className="mt-1 text-sm text-slate-400">{signal.description}</p>

                            <div className="mt-3 flex items-center gap-4 text-xs text-slate-500 border-t border-slate-800/50 pt-2">
                                <span className="flex items-center gap-1">
                                    <Server className="w-3 h-3" /> {signal.service}
                                </span>
                                <span className="flex items-center gap-1">
                                    <Activity className="w-3 h-3" /> {signal.domain}
                                </span>
                                <span className="ml-auto flex items-center gap-1 text-slate-600">
                                    Source: {signal.source}
                                </span>
                            </div>
                        </div>
                    </div>
                );
            })}
        </div>
    );
}
