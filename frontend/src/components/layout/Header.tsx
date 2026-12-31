import { Plus } from "lucide-react";
import Link from "next/link";

export function Header({ onNewChat, disabled }: { onNewChat?: () => void; disabled?: boolean }) {
  return (
    <header className="sticky top-0 z-10 flex items-center justify-between gap-3 border-b border-line bg-app-bg/80 px-4 py-3 backdrop-blur">
      <div className="flex items-center gap-4">
        <Link href="/" className="font-bold tracking-wide">Alumnx <span className="text-orange-300">AI Copilot</span></Link>
        {onNewChat && <button onClick={onNewChat} disabled={disabled} className="flex items-center gap-1.5 whitespace-nowrap rounded-full bg-brand px-4 py-1.5 text-sm font-medium text-black shadow-[0_0_18px_#ff946699] hover:brightness-110 disabled:opacity-50"><Plus aria-hidden size={16} />New chat</button>}
      </div>
      <nav className="flex items-center gap-4 text-sm">
        <Link href="/#chat" className="hover:text-orange-300 max-sm:hidden">Chat</Link>
        <Link href="/#jobs" className="hover:text-orange-300 max-sm:hidden">Jobs</Link>
        <Link href="/admin" className="rounded-md border border-orange-300 px-3 py-1.5 text-orange-300 hover:bg-orange-500/20">Admin</Link>
      </nav>
    </header>
  );
}
