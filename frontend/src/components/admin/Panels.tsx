
"use client";

import {
  Bar,
  Cell,
  ComposedChart,
  Legend,
  Line,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import type {
  FeedbackCount,
  Stats,
} from "@/types/analytics";

const tip = {
  background: "#272029",
  border: "1px solid #41333f",
  borderRadius: 8,
};

const axis = {
  fill: "#a1a1aa",
  fontSize: 12,
};

const HUMAN_COLORS: Record<string, string> = {
  happy: "#4ade80",
  neutral: "#facc15",
  not_happy: "#f87171",
};

const AI_COLORS: Record<string, string> = {
  positive: "#4ade80",
  neutral: "#facc15",
  negative: "#f87171",
};

export function Panel({
  title,
  empty,
  className = "",
  children,
}: {
  title: string;
  empty: boolean;
  className?: string;
  children: React.ReactNode;
}) {
  return (
    <section className={`frame min-w-0 rounded-xl p-4 ${className}`}>
      <h2 className="mb-3 font-semibold">{title}</h2>
      {empty ? (
        <p className="text-sm text-zinc-400">No data yet.</p>
      ) : (
        children
      )}
    </section>
  );
}

export function ShareBars({
  data,
}: {
  data: Record<string, number>;
}) {
  const entries = Object.entries(data).sort(
    (a, b) => b[1] - a[1]
  );

  const total = entries.reduce(
    (sum, [, value]) => sum + value,
    0
  );

  return (
    <>
      {entries.map(([name, value]) => {
        const percentage = total
          ? Math.round((value / total) * 100)
          : 0;

        return (
          <div key={name} className="mt-3 text-sm">
            <p className="flex justify-between gap-2">
              <span className="break-all">{name.replace(/_/g, " ")}</span>
              <span>{value} ({percentage}%)</span>
            </p>

            <div className="mt-1 h-2 rounded bg-white/5">
              <div
                className="h-2 rounded bg-linear-to-r from-orange-400 to-rose-400"
                style={{ width: `${percentage}%` }}
              />
            </div>
          </div>
        );
      })}
    </>
  );
}

function SentimentChart({
  data,
  colors,
  label,
}: {
  data: FeedbackCount[];
  colors: Record<string, string>;
  label: string;
}) {
  const rows = data.map((item) => ({
    name: item.sentiment,
    value: item.total,
  }));

  const total = rows.reduce(
    (sum, item) => sum + item.value,
    0
  );

  if (total === 0) {
    return (
      <p className="text-sm text-zinc-400">
        No {label.toLowerCase()} yet.
      </p>
    );
  }

  return (
    <div className="flex flex-wrap items-center justify-center gap-4">
      <div className="relative size-36">
        <PieChart width={144} height={144}>
          <Pie
            data={rows}
            dataKey="value"
            innerRadius={48}
            outerRadius={70}
            stroke="none"
          >
            {rows.map((item) => (
              <Cell
                key={item.name}
                fill={colors[item.name] ?? "#b78cff"}
              />
            ))}
          </Pie>

          <Tooltip
            contentStyle={tip}
            itemStyle={{ color: "#fff" }}
          />
        </PieChart>

        <p className="pointer-events-none absolute inset-0 grid place-content-center text-center text-xs text-zinc-400">
          <b className="text-lg text-white">
            {total.toLocaleString()}
          </b>
          Responses
        </p>
      </div>

      <ul className="space-y-2 text-sm">
        {rows.map((item) => (
          <li
            key={item.name}
            className="flex items-center gap-2"
          >
            <i
              className="size-2.5 rounded-full"
              style={{
                background: colors[item.name] ?? "#b78cff",
              }}
            />
            <span className="capitalize">
              {item.name.replace(/_/g, " ")}
            </span>
            <span className="ml-auto pl-3">
              {Math.round((item.value / total) * 100)}%
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}

export function HumanSentiment({
  data,
}: {
  data: FeedbackCount[];
}) {
  return (
    <SentimentChart
      data={data}
      colors={HUMAN_COLORS}
      label="Human feedback"
    />
  );
}

export function AISentiment({
  data,
}: {
  data: FeedbackCount[];
}) {
  return (
    <SentimentChart
      data={data}
      colors={AI_COLORS}
      label="AI evaluated sentiment"
    />
  );
}

export function Trend({
  data,
}: {
  data: Stats["usage"]["trends"];
}) {
  return (
    <ResponsiveContainer width="100%" height={260}>
      <ComposedChart data={data}>
        <XAxis dataKey="date" tick={axis} />

        <YAxis
          yAxisId="tokens"
          tick={axis}
          width={45}
          tickFormatter={(value) =>
            Intl.NumberFormat("en", {
              notation: "compact",
            }).format(value)
          }
        />

        <YAxis
          yAxisId="cost"
          orientation="right"
          tick={axis}
          width={55}
          tickFormatter={(value) => `$${value}`}
        />

        <Tooltip contentStyle={tip} />
        <Legend />

        <Bar
          yAxisId="tokens"
          dataKey="total_tokens"
          name="Total tokens"
          fill="#ff9466"
          radius={4}
        />

        <Line
          yAxisId="cost"
          dataKey="estimated_cost_usd"
          name="Estimated cost (USD)"
          stroke="#b78cff"
          strokeWidth={2}
        />
      </ComposedChart>
    </ResponsiveContainer>
  );
}

export function ConversationActivity({
  data,
}: {
  data: Stats["conversations"];
}) {
  const rows = [
    {
      label: "Conversations today",
      value: data.conversations_today,
    },
    {
      label: "Conversations in last 7 days",
      value: data.conversations_last_7_days,
    },
    {
      label: "Total messages",
      value: data.total_messages,
    },
    {
      label: "User messages",
      value: data.user_messages,
    },
    {
      label: "Assistant messages",
      value: data.assistant_messages,
    },
  ];

  return (
    <div className="space-y-4">
      {rows.map((item) => (
        <div
          key={item.label}
          className="flex items-center justify-between gap-3 text-sm"
        >
          <span className="text-zinc-400">{item.label}</span>
          <span className="font-semibold tabular-nums">
            {item.value.toLocaleString()}
          </span>
        </div>
      ))}
    </div>
  );
}
