import React from "react";
import { clsx } from "clsx";
import { CheckCircle2, AlertTriangle, ShieldAlert } from "lucide-react";

interface StateIndicatorProps {
    state: "STABLE" | "DEGRADED" | "AT-RISK";
    since: string;
}

export function StateIndicator({ state, since }: StateIndicatorProps) {
    const date = new Date(since).toLocaleTimeString();

    return (
        <div className="flex flex-col items-center justify-center p-8 bg-white/5 backdrop-blur-sm rounded-2xl border border-white/10 shadow-2xl">
            <div className="relative">
                <div
                    className={clsx(
                        "absolute inset-0 rounded-full opacity-20 blur-xl animate-pulse",
                        {
                            "bg-emerald-500": state === "STABLE",
                            "bg-amber-500": state === "DEGRADED",
                            "bg-rose-500": state === "AT-RISK",
                        }
                    )}
                />
                <div
                    className={clsx(
                        "relative flex items-center justify-center w-24 h-24 rounded-full border-4 shadow-inner",
                        {
                            "border-emerald-500 bg-emerald-500/10 text-emerald-400": state === "STABLE",
                            "border-amber-500 bg-amber-500/10 text-amber-400": state === "DEGRADED",
                            "border-rose-500 bg-rose-500/10 text-rose-400": state === "AT-RISK",
                        }
                    )}
                >
                    {state === "STABLE" && <CheckCircle2 className="w-12 h-12" />}
                    {state === "DEGRADED" && <AlertTriangle className="w-12 h-12" />}
                    {state === "AT-RISK" && <ShieldAlert className="w-12 h-12" />}
                </div>
            </div>

            <h2 className="mt-6 text-2xl font-bold tracking-wider text-white">
                {state}
            </h2>
            <p className="mt-2 text-sm font-medium text-slate-400">
                Computed at <span className="font-mono text-slate-300">{date}</span>
            </p>
        </div>
    );
}
