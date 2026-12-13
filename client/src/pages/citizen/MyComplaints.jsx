import { useCallback, useEffect, useMemo, useState } from "react";
import { FilePlus2, LoaderCircle, Search } from "lucide-react";
import { Link } from "react-router-dom";
import toast from "react-hot-toast";
import API from "../../services/api";

const statusStyles = {
  Submitted: "bg-amber-50 text-amber-700",
  Pending: "bg-amber-50 text-amber-700",
  "Under Review": "bg-violet-50 text-violet-700",
  Assigned: "bg-indigo-50 text-indigo-700",
  "In Progress": "bg-blue-50 text-blue-700",
  Resolved: "bg-emerald-50 text-emerald-700",
  Rejected: "bg-rose-50 text-rose-700",
};

function MyComplaints() {
  const [complaints, setComplaints] = useState([]);
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("All");
  const [sortNewest, setSortNewest] = useState(true);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadComplaints = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const { data } = await API.get("/complaints/my");
      setComplaints(data);
    } catch (requestError) {
      const message = requestError.response?.data?.detail || "Unable to load your complaints.";
      setError(message);
      toast.error(message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { loadComplaints(); }, [loadComplaints]);

  const filtered = useMemo(() => complaints.filter((complaint) => {
    const query = search.trim().toLowerCase();
    const matchesSearch = !query || complaint.title.toLowerCase().includes(query) || complaint.complaint_id.toLowerCase().includes(query);
    return matchesSearch && (status === "All" || complaint.status === status);
  }).sort((a, b) => sortNewest ? new Date(b.created_at) - new Date(a.created_at) : new Date(a.created_at) - new Date(b.created_at)), [complaints, search, status, sortNewest]);

  return <div className="space-y-6">
    <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between"><header><p className="text-xs font-semibold uppercase tracking-[0.15em] text-[#176B4D]">Your activity</p><h1 className="mt-2 text-2xl font-bold tracking-tight text-[#102C46]">My complaints</h1><p className="mt-1 text-sm text-slate-500">Search and track every report you’ve submitted.</p></header><Link to="/citizen/complaints/new" className="inline-flex min-h-10 items-center justify-center gap-2 rounded-xl bg-[#176B4D] px-4 text-sm font-semibold text-white"><FilePlus2 size={16} /> New complaint</Link></div>
    <section className="rounded-2xl border border-slate-200/80 bg-white shadow-sm"><div className="flex flex-col gap-3 border-b border-slate-100 p-5 sm:flex-row"><label className="flex h-10 flex-1 items-center gap-2 rounded-xl border border-slate-200 px-3 text-slate-400"><Search size={16} /><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search by title or complaint ID" className="min-w-0 flex-1 text-sm outline-none" /></label><select value={status} onChange={(event) => setStatus(event.target.value)} className="h-10 rounded-xl border border-slate-200 px-3 text-sm"><option>All</option>{["Submitted", "Pending", "Under Review", "Assigned", "In Progress", "Resolved", "Rejected"].map((item) => <option key={item}>{item}</option>)}</select><select value={sortNewest ? "Newest first" : "Oldest first"} onChange={(event) => setSortNewest(event.target.value === "Newest first")} className="h-10 rounded-xl border border-slate-200 px-3 text-sm"><option>Newest first</option><option>Oldest first</option></select></div>
      {loading ? <div className="space-y-3 p-5">{[1, 2, 3].map((item) => <div key={item} className="h-20 animate-pulse rounded-xl bg-slate-100" />)}</div> : error ? <div className="p-10 text-center text-sm text-rose-600"><p>{error}</p><button type="button" onClick={loadComplaints} className="mt-4 rounded-lg bg-[#176B4D] px-4 py-2 text-xs font-semibold text-white">Retry</button></div> : filtered.length === 0 ? <div className="p-10 text-center"><p className="font-semibold text-[#102C46]">{complaints.length ? "No complaints match your filters" : "You have not submitted any complaints yet."}</p><Link to="/citizen/complaints/new" className="mt-4 inline-flex items-center gap-2 rounded-lg bg-[#176B4D] px-4 py-2 text-sm font-semibold text-white"><FilePlus2 size={15} /> Submit a complaint</Link></div> : <div className="divide-y divide-slate-100">{filtered.map((complaint) => <article key={complaint.complaint_id} className="flex flex-col gap-3 p-5 sm:flex-row sm:items-center sm:justify-between"><div><p className="text-xs font-semibold text-[#176B4D]">{complaint.complaint_id}</p><h2 className="mt-1 font-semibold text-[#172B3A]">{complaint.title}</h2><p className="mt-1 text-xs text-slate-500">{complaint.category} · {new Date(complaint.created_at).toLocaleDateString()}</p></div><div className="flex items-center gap-3"><span className={`rounded-full px-3 py-1.5 text-xs font-semibold ${statusStyles[complaint.status] || "bg-slate-100 text-slate-600"}`}>{complaint.status}</span><Link to={`/citizen/complaints/${complaint.complaint_id}`} className="text-sm font-semibold text-[#176B4D] hover:underline">View details</Link></div></article>)}</div>}
    </section>
  </div>;
}

export default MyComplaints;
