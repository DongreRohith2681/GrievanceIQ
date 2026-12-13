import { ClipboardList, Clock3, LoaderCircle, CircleCheck } from "lucide-react";

const stats = [
  { label: "Total complaints", key: "total_complaints", icon: ClipboardList, tone: "navy", note: "All your submissions" },
  { label: "Pending", key: "pending_complaints", icon: Clock3, tone: "amber", note: "Awaiting review" },
  { label: "In progress", key: "in_progress_complaints", icon: LoaderCircle, tone: "blue", note: "Being addressed" },
  { label: "Resolved", key: "resolved_complaints", icon: CircleCheck, tone: "green", note: "Issues closed" },
];

const tones = {
  navy: "bg-[#102C46]/[0.07] text-[#102C46]",
  amber: "bg-amber-50 text-amber-700",
  blue: "bg-blue-50 text-blue-700",
  green: "bg-emerald-50 text-[#176B4D]",
};

function StatsOverview({ statsData, loading }) {
  return (
    <section aria-label="Complaint statistics" className="grid grid-cols-2 gap-3 sm:gap-4 xl:grid-cols-4">
      {stats.map(({ label, key, icon: Icon, tone, note }) => <article key={key} className="rounded-2xl border border-slate-200/80 bg-white p-4 shadow-sm sm:p-5">
        <div className="flex items-start justify-between gap-2"><div className={`grid size-10 place-items-center rounded-xl ${tones[tone]}`}><Icon size={19} /></div><span className="rounded-full bg-slate-50 px-2 py-1 text-[10px] font-medium text-slate-500">Live overview</span></div>
        {loading ? <div className="mt-5 h-9 w-16 animate-pulse rounded-lg bg-slate-200" /> : <p className="mt-5 text-3xl font-bold tracking-tight text-[#102C46]">{String(statsData?.[key] || 0).padStart(2, "0")}</p>}
        <p className="mt-1 text-sm font-semibold text-[#172B3B]">{label}</p><p className="mt-1 text-xs text-slate-500">{note}</p>
      </article>)}
    </section>
  );
}

export default StatsOverview;
