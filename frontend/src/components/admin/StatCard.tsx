import type { LucideIcon } from "lucide-react";

export function StatCard({ name, value, change, icon: Icon }: { name: string; value?: string; change?: number; icon: LucideIcon }) {
  return (
    <div className="frame lift flex items-center gap-4 rounded-xl p-4">
      <Icon aria-hidden size={30} className="shrink-0 text-orange-300" />
      <div>
        <p className="text-sm text-zinc-400">{name}</p>
        <p className="text-2xl font-bold">{value ?? "–"}
          {change != null && <span className={`ml-2 text-sm ${change >= 0 ? "text-green-400" : "text-red-400"}`}>{change >= 0 ? "↑" : "↓"}{Math.abs(change)}%</span>}
        </p>
      </div>
    </div>
  );
}
