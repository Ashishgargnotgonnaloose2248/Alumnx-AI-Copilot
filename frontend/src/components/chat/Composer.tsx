"use client";
import { ArrowUp, Plus } from "lucide-react";
import { useState } from "react";

export function Composer({ disabled, onSend }: { disabled: boolean; onSend: (t: string) => Promise<boolean> }) {
  const [draft, setDraft] = useState("");
  async function submit() {
    const text = draft.trim();
    if (!text || disabled) return;
    setDraft("");
    if (!(await onSend(text))) setDraft(current => current || text);
  }
  return (
    <form onSubmit={e => { e.preventDefault(); submit(); }} className="flex items-end gap-2 rounded-[28px] border border-white/20 bg-raise p-2 shadow-[0_0_40px_#ff946655] focus-within:border-orange-300">
      <a href="#jobs" aria-label="Upload resume" title="Upload resume" className="grid size-10 shrink-0 place-items-center rounded-full text-zinc-300 hover:bg-white/10"><Plus aria-hidden /></a>
      <textarea value={draft} onChange={e => setDraft(e.target.value)} rows={1} aria-label="Message" placeholder="Ask about Alumnx"
        onKeyDown={e => { if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) { e.preventDefault(); submit(); } }}
        className="max-h-32 min-w-0 flex-1 resize-none bg-transparent py-2 outline-none [field-sizing:content]" />
      <button disabled={disabled || !draft.trim()} aria-label="Send" className="grid size-10 shrink-0 place-items-center rounded-full bg-brand text-lg text-black disabled:opacity-30"><ArrowUp aria-hidden size={20} /></button>
    </form>
  );
}
