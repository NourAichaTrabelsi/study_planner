"use client";

import { useState } from "react";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

type GenerateRequest = {
  topic: string;
  available_hours_per_week: number;
  weeks_or_deadline: string;
  current_level: string;
  max_revisions?: number;
};

type Phase = {
  name?: string;
  topics?: string[];
  suggested_hours?: number;
  rationale?: string;
};

type GenerateResponse = {
  topic: string;
  curriculum_proposal: string;
  curriculum_phases: Phase[];
  time_estimate: string;
  total_estimated_hours: number;
  feasible: boolean;
  time_concerns: string[];
  critic_feedback: string;
  approved: boolean;
  issues: string[];
  revision: number;
};

export default function Home() {
  const [form, setForm] = useState<GenerateRequest>({
    topic: "",
    available_hours_per_week: 10,
    weeks_or_deadline: "8 weeks",
    current_level: "beginner",
    max_revisions: 2,
  });
  const [plan, setPlan] = useState<GenerateResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setPlan(null);
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/generate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || res.statusText || "Request failed");
      }
      const data: GenerateResponse = await res.json();
      setPlan(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen bg-stone-100 dark:bg-stone-900 text-stone-900 dark:text-stone-100 font-sans">
      <div className="max-w-2xl mx-auto px-4 py-10">
        <header className="mb-10">
          <h1 className="text-2xl font-bold tracking-tight text-stone-800 dark:text-stone-200">
            Study Plan Generator
          </h1>
          <p className="text-stone-600 dark:text-stone-400 mt-1">
            Curriculum, time-estimation, and critic agents work together to produce a validated plan.
          </p>
        </header>

        <form onSubmit={handleSubmit} className="space-y-4 mb-10">
          <div>
            <label className="block text-sm font-medium text-stone-700 dark:text-stone-300 mb-1">
              Topic / subject
            </label>
            <input
              type="text"
              required
              value={form.topic}
              onChange={(e) => setForm((f) => ({ ...f, topic: e.target.value }))}
              placeholder="e.g. Python for data science"
              className="w-full rounded-lg border border-stone-300 dark:border-stone-600 bg-white dark:bg-stone-800 px-3 py-2 text-stone-900 dark:text-stone-100 placeholder:text-stone-400 focus:outline-none focus:ring-2 focus:ring-amber-500"
            />
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-stone-700 dark:text-stone-300 mb-1">
                Hours per week
              </label>
              <input
                type="number"
                min={0.5}
                max={80}
                step={0.5}
                value={form.available_hours_per_week}
                onChange={(e) =>
                  setForm((f) => ({
                    ...f,
                    available_hours_per_week: Number(e.target.value) || 10,
                  }))
                }
                className="w-full rounded-lg border border-stone-300 dark:border-stone-600 bg-white dark:bg-stone-800 px-3 py-2 text-stone-900 dark:text-stone-100 focus:outline-none focus:ring-2 focus:ring-amber-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-stone-700 dark:text-stone-300 mb-1">
                Time constraint
              </label>
              <input
                type="text"
                value={form.weeks_or_deadline}
                onChange={(e) =>
                  setForm((f) => ({ ...f, weeks_or_deadline: e.target.value }))
                }
                placeholder="e.g. 8 weeks or by March 1"
                className="w-full rounded-lg border border-stone-300 dark:border-stone-600 bg-white dark:bg-stone-800 px-3 py-2 text-stone-900 dark:text-stone-100 placeholder:text-stone-400 focus:outline-none focus:ring-2 focus:ring-amber-500"
              />
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-stone-700 dark:text-stone-300 mb-1">
              Current level
            </label>
            <select
              value={form.current_level}
              onChange={(e) =>
                setForm((f) => ({ ...f, current_level: e.target.value }))
              }
              className="w-full rounded-lg border border-stone-300 dark:border-stone-600 bg-white dark:bg-stone-800 px-3 py-2 text-stone-900 dark:text-stone-100 focus:outline-none focus:ring-2 focus:ring-amber-500"
            >
              <option value="beginner">Beginner</option>
              <option value="intermediate">Intermediate</option>
              <option value="advanced">Advanced</option>
            </select>
          </div>
          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-lg bg-amber-600 hover:bg-amber-700 disabled:bg-stone-400 text-white font-medium py-2.5 px-4 transition-colors"
          >
            {loading ? "Generating plan…" : "Generate study plan"}
          </button>
        </form>

        {error && (
          <div className="mb-6 rounded-lg bg-red-100 dark:bg-red-900/30 border border-red-200 dark:border-red-800 text-red-800 dark:text-red-200 px-4 py-3">
            {error}
          </div>
        )}

        {plan && (
          <section className="space-y-6 rounded-xl border border-stone-200 dark:border-stone-700 bg-white dark:bg-stone-800 p-6 shadow-sm">
            <div className="flex items-center justify-between gap-4 flex-wrap">
              <h2 className="text-lg font-semibold text-stone-800 dark:text-stone-200">
                {plan.topic}
              </h2>
              <span
                className={`rounded-full px-3 py-1 text-sm font-medium ${
                  plan.approved
                    ? "bg-emerald-100 dark:bg-emerald-900/40 text-emerald-800 dark:text-emerald-200"
                    : "bg-amber-100 dark:bg-amber-900/40 text-amber-800 dark:text-amber-200"
                }`}
              >
                {plan.approved ? "Approved" : "Needs revision"}
              </span>
            </div>

            <div>
              <h3 className="text-sm font-medium text-stone-600 dark:text-stone-400 mb-1">
                Roadmap
              </h3>
              <p className="text-stone-700 dark:text-stone-300 whitespace-pre-wrap">
                {plan.curriculum_proposal}
              </p>
            </div>

            {plan.curriculum_phases?.length > 0 && (
              <div>
                <h3 className="text-sm font-medium text-stone-600 dark:text-stone-400 mb-2">
                  Phases
                </h3>
                <ul className="space-y-3">
                  {plan.curriculum_phases.map((phase, i) => (
                    <li
                      key={i}
                      className="rounded-lg border border-stone-200 dark:border-stone-600 p-3 bg-stone-50 dark:bg-stone-800/50"
                    >
                      <div className="font-medium text-stone-800 dark:text-stone-200">
                        {phase.name ?? `Phase ${i + 1}`}
                      </div>
                      {phase.topics?.length ? (
                        <ul className="mt-1 list-disc list-inside text-sm text-stone-600 dark:text-stone-400">
                          {phase.topics.map((t, j) => (
                            <li key={j}>{t}</li>
                          ))}
                        </ul>
                      ) : null}
                      <div className="mt-1 text-sm text-stone-500 dark:text-stone-500">
                        {phase.suggested_hours != null &&
                          `~${phase.suggested_hours} hrs`}
                        {phase.rationale && ` · ${phase.rationale}`}
                      </div>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            <div>
              <h3 className="text-sm font-medium text-stone-600 dark:text-stone-400 mb-1">
                Time estimate
              </h3>
              <p className="text-stone-700 dark:text-stone-300">
                {plan.time_estimate}
              </p>
              <p className="text-sm text-stone-500 dark:text-stone-500 mt-1">
                Total: ~{plan.total_estimated_hours} hours ·{" "}
                {plan.feasible ? "Feasible" : "Tight or over budget"}
              </p>
              {plan.time_concerns?.length > 0 && (
                <ul className="mt-2 list-disc list-inside text-sm text-amber-700 dark:text-amber-300">
                  {plan.time_concerns.map((c, i) => (
                    <li key={i}>{c}</li>
                  ))}
                </ul>
              )}
            </div>

            <div>
              <h3 className="text-sm font-medium text-stone-600 dark:text-stone-400 mb-1">
                Critic feedback
              </h3>
              <p className="text-stone-700 dark:text-stone-300 whitespace-pre-wrap">
                {plan.critic_feedback}
              </p>
              {plan.issues?.length > 0 && (
                <ul className="mt-2 list-disc list-inside text-sm text-stone-600 dark:text-stone-400">
                  {plan.issues.map((issue, i) => (
                    <li key={i}>{issue}</li>
                  ))}
                </ul>
              )}
            </div>

            {plan.revision > 0 && (
              <p className="text-xs text-stone-500 dark:text-stone-500">
                Plan revised {plan.revision} time(s) by the agents.
              </p>
            )}
          </section>
        )}
      </div>
    </div>
  );
}
