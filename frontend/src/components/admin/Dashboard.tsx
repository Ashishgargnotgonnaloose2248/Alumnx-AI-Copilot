
"use client";

import {
  DollarSign,
  Layers,
  MessageCircle,
  MessagesSquare,
} from "lucide-react";

import { useEffect, useState } from "react";
import { getStats } from "@/services/analyticsService";
import type { Stats } from "@/types/analytics";

import {
  AISentiment,
  ConversationActivity,
  HumanSentiment,
  Panel,
  ShareBars,
  Trend,
} from "./Panels";

import { StatCard } from "./StatCard";

export function Dashboard() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let live = true;

    getStats()
      .then((data) => {
        if (live) {
          setStats(data);
          setError("");
        }
      })
      .catch((err) => {
        if (live) {
          setError(
            err instanceof Error
              ? err.message
              : "Unable to load analytics."
          );
        }
      })
      .finally(() => {
        if (live) {
          setLoading(false);
        }
      });

    return () => {
      live = false;
    };
  }, []);

  const number = (value?: number) =>
    value == null
      ? undefined
      : Intl.NumberFormat("en", {
          notation: value >= 1_000_000 ? "compact" : "standard",
          maximumFractionDigits: 2,
        }).format(value);

  const categories = Object.fromEntries(
    (stats?.feedback.category_breakdown ?? []).map(
      (item) => [item.category, item.total]
    )
  );

  return (
    <main className="mx-auto max-w-6xl px-4 py-6">
      <div>
        <h1 className="text-2xl font-bold">
          Agent analytics
        </h1>

        <p className="text-sm text-zinc-400">
          Feedback, sentiment, token usage and estimated cost
        </p>
      </div>

      {loading && (
        <p className="mt-6 animate-pulse text-sm text-zinc-400">
          Loading analytics...
        </p>
      )}

      {error && (
        <p role="alert" className="mt-4 text-orange-300">
          {error}
        </p>
      )}

      {stats && (
        <>
          <div className="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard
              icon={MessageCircle}
              name="Conversations"
              value={number(stats.conversations.total_conversations)}
            />

            <StatCard
              icon={MessagesSquare}
              name="User queries"
              value={number(stats.conversations.user_messages)}
            />

            <StatCard
              icon={Layers}
              name="Total tokens"
              value={number(stats.usage.summary.total_tokens)}
            />

            <StatCard
              icon={DollarSign}
              name="Estimated cost"
              value={`$${stats.usage.summary.estimated_cost_usd.toFixed(4)}`}
            />
          </div>

          <div className="mt-3 grid gap-3 md:grid-cols-2">
            <Panel
              title="Human-provided feedback"
              empty={!stats.feedback.sentiment_sources.human_provided.length}
            >
              <HumanSentiment
                data={stats.feedback.sentiment_sources.human_provided}
              />
            </Panel>

            <Panel
              title="AI-evaluated sentiment"
              empty={!stats.feedback.sentiment_sources.ai_evaluated.length}
            >
              <AISentiment
                data={stats.feedback.sentiment_sources.ai_evaluated}
              />
            </Panel>
          </div>

          <div className="mt-3 grid gap-3 md:grid-cols-2">
            <Panel
              title="Feedback categories"
              empty={stats.feedback.category_breakdown.length === 0}
            >
              <ShareBars data={categories} />
            </Panel>

            <Panel
              title="Conversation activity"
              empty={stats.conversations.total_conversations === 0}
            >
              <ConversationActivity data={stats.conversations} />
            </Panel>
          </div>

          <div className="mt-3 grid gap-3">
            <Panel
              title="Daily token usage and estimated cost"
              empty={stats.usage.trends.length === 0}
            >
              <Trend data={stats.usage.trends} />
            </Panel>
          </div>

          <div className="mt-3 grid gap-3 sm:grid-cols-2">
            <StatCard
              icon={MessageCircle}
              name="Total feedback"
              value={number(stats.feedback.feedback_summary.total_feedback)}
            />

            <StatCard
              icon={Layers}
              name="AI operations tracked"
              value={number(stats.usage.summary.total_operations)}
            />
          </div>
        </>
      )}
    </main>
  );
}
