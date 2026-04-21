import React from "react";
import { Signal } from "@/lib/types";
import { FileText, Cpu, Globe, AlertTriangle } from "lucide-react";

interface EvidencePanelProps {
    evidence: Signal[];
}

export function EvidencePanel({ evidence }: EvidencePanelProps) {
    if (evidence.length === 0) {
        return (
            <div className="text-center p-6 text-slate-500 text-sm">
                No evidence available.
            </div>
        );
    }

    return (
        <div className="bg-slate-900 border border-slate-800 rounded-lg overflow-hidden">
            <div className="px-4 py-3 bg-slate-800/50 border-b border-slate-700 font-semibold text-slate-200 flex items-center gap-2">
                <FileText className="w-4 h-4 text-indigo-400" />
                Evidence Log
            </div>
            <div className="divide-y divide-slate-800/50 max-h-[300px] overflow-y-auto">
                {evidence.map((signal) => (
                    <div key={signal.signal_id} className="p-4 hover:bg-slate-800/30 transition-colors">
                        <div className="flex items-start justify-between">
                            <div className="space-y-1">
                                <div className="flex items-center gap-2 text-sm font-medium text-slate-200">
                                    <span className="font-mono text-xs text-slate-500">#{signal.signal_id}</span>
                                    <span>{signal.signal_type}</span>
                                </div>
                                <p className="text-sm text-slate-400 leading-relaxed">
                                    {signal.description}
                                </p>
                                <div className="flex items-center gap-3 mt-2">
                                    <span className="text-xs px-2 py-0.5 rounded bg-slate-800 text-slate-400 border border-slate-700">
                                        {signal.domain}
                                    </span>
                                    <span className="text-xs text-slate-500">
                                        Confidence: <span className="text-slate-300">{signal.confidence}</span>
                                    </span>
                                </div>
                            </div>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}
