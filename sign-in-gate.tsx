"use client";

import { useState } from "react";
import { LockKeyhole, ShieldCheck } from "lucide-react";

/**
 * NIBVOK sign-in gate — the door to the member console.
 *
 * Rendered full-screen before the dashboard mounts. Sign-in is a static
 * demo: nothing leaves the browser, any email/password combination opens
 * the workspace (or use the one-click demo bypass).
 *
 * Props:
 *   onSignIn(email) — called when the member signs in (or picks the demo).
 *
 * Design language: stone-900 dark gate · emerald-700 action · amber-free ·
 * JetBrains Mono (font-mono) for the governance microcopy.
 */
export default function SignInGate({
  onSignIn,
}: {
  onSignIn: (email: string) => void;
}) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  return (
    <div className="flex min-h-dvh items-center justify-center bg-stone-900 px-4 py-10">
      <div
        aria-hidden
        className="pointer-events-none fixed inset-0 bg-[radial-gradient(60%_50%_at_50%_0%,rgba(16,185,129,0.14),transparent)]"
      />
      <div className="relative w-full max-w-md rounded-2xl border border-stone-700 bg-stone-800/80 p-7 shadow-2xl shadow-black/50">
        <div className="flex items-center justify-between">
          <p className="font-mono text-lg font-bold tracking-tight text-white">
            NIBVOK
          </p>
          <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-800 bg-emerald-950/60 px-2.5 py-1 font-mono text-[10px] font-bold tracking-[0.14em] text-emerald-400 uppercase">
            <LockKeyhole className="h-3 w-3" />
            member gate
          </span>
        </div>
        <h1 className="mt-5 text-2xl font-bold tracking-tight text-white">
          Sign in to your console
        </h1>
        <p className="mt-2 text-sm leading-relaxed text-stone-400">
          The chat where you run the company — and the agents. Roster, projects,
          plugins and purchases in one governed place.
        </p>
        <form
          className="mt-6 space-y-3"
          onSubmit={(e) => {
            e.preventDefault();
            onSignIn(email || "demo@nibvok.com");
          }}
        >
          <input
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="you@company.com"
            className="w-full rounded-lg border border-stone-600 bg-stone-900 px-3.5 py-2.5 text-sm text-stone-100 placeholder:text-stone-500 focus:border-emerald-500 focus:outline-none"
          />
          <input
            type="password"
            required
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Password"
            className="w-full rounded-lg border border-stone-600 bg-stone-900 px-3.5 py-2.5 text-sm text-stone-100 placeholder:text-stone-500 focus:border-emerald-500 focus:outline-none"
          />
          <button
            type="submit"
            className="w-full cursor-pointer rounded-lg bg-emerald-700 px-4 py-2.5 text-sm font-bold text-white transition-colors hover:bg-emerald-800"
          >
            Sign in to the console
          </button>
          <button
            type="button"
            onClick={() => onSignIn("demo@nibvok.com")}
            className="w-full cursor-pointer rounded-lg border border-stone-600 px-4 py-2.5 text-sm font-semibold text-stone-300 transition-colors hover:bg-stone-700/50"
          >
            Enter the demo workspace
          </button>
        </form>
        <p className="mt-4 flex items-center gap-1.5 font-mono text-[10.5px] text-stone-500">
          <ShieldCheck className="h-3.5 w-3.5 text-emerald-600" />
          every session logged to the SHA-256 ledger · fail-closed
        </p>
        <p className="mt-2 border-t border-stone-700 pt-4 font-mono text-[10.5px] leading-relaxed text-stone-500">
          demo console · nothing leaves your browser · governed boundary
          $3,588/yr · the brain is not the boundary
        </p>
      </div>
    </div>
  );
}
