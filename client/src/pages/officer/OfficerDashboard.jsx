import { useCallback, useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  CheckCircle2,
  Clock3,
  FileText,
  LoaderCircle,
  LogOut,
  Search,
  UserRound,
  Filter,
  ChevronLeft,
  ChevronRight,
  Clock,
  Flame,
  AlertTriangle,
  RotateCcw,
  X
} from "lucide-react";
import toast from "react-hot-toast";
import { useAuth } from "../../context/AuthContext";
import { getOfficerComplaints, getOfficerStats } from "../../services/officer";

const statusStyle = {
  Submitted: "bg-amber-50 text-amber-700 border-amber-200",
  Pending: "bg-amber-50 text-amber-700 border-amber-200",
  "Under Review": "bg-violet-50 text-violet-700 border-violet-200",
  Assigned: "bg-indigo-50 text-indigo-700 border-indigo-200",
  "In Progress": "bg-blue-50 text-blue-700 border-blue-200",
  Resolved: "bg-emerald-50 text-emerald-700 border-emerald-200",
  Closed: "bg-emerald-50 text-emerald-700 border-emerald-200",
  Rejected: "bg-rose-50 text-rose-700 border-rose-200"
};

const priorityTone = {
  Critical: "bg-rose-100 text-rose-800 border-rose-300 font-bold",
  High: "bg-orange-100 text-orange-800 border-orange-300",
  Normal: "bg-slate-100 text-slate-700 border-slate-200",
  Medium: "bg-slate-100 text-slate-700 border-slate-200",
  Low: "bg-slate-50 text-slate-600 border-slate-100"
};

const cards = [
  ["Total assigned", "total_assigned", FileText],
  ["Pending review", "pending", Clock3],
  ["In progress", "in_progress", LoaderCircle],
  ["Resolved", "resolved", CheckCircle2]
];

function OfficerDashboard() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [stats, setStats] = useState(null);
  const [data, setData] = useState({ items: [], pages: 0, total: 0, page: 1 });
  const [filters, setFilters] = useState({
    search: "",
    status: "",
    priority: "",
    category: "",
    is_overdue: "",
    is_escalated: "",
    sort: "newest",
    page: 1,
    page_size: 15
  });
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [showAdvanced, setShowAdvanced] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const params = {};
      Object.entries(filters).forEach(([k, v]) => {
        if (v !== "" && v !== null && v !== undefined) {
          if (k === "is_overdue" || k === "is_escalated") {
            params[k] = v === "true";
          } else {
            params[k] = v;
          }
        }
      });

      const [statsData, complaints] = await Promise.all([
        getOfficerStats(),
        getOfficerComplaints(params)
      ]);
      setStats(statsData);
      setData(complaints);
      if (complaints.items) {
        setCategories((curr) => [...new Set([...curr, ...complaints.items.map((i) => i.category)])]);
      }
    } catch (requestError) {
      const message = requestError.response?.data?.detail || "Unable to load officer dashboard.";
      setError(message);
      toast.error(message);
    } finally {
      setLoading(false);
    }
  }, [filters]);

  useEffect(() => {
    load();
  }, [load]);

  const update = (key, value) => {
    setFilters((current) => ({ ...current, [key]: value, page: 1 }));
  };

  const clearFilters = () => {
    setFilters({
      search: "",
      status: "",
      priority: "",
      category: "",
      is_overdue: "",
      is_escalated: "",
      sort: "newest",
      page: 1,
      page_size: 15
    });
  };

  const hasActiveFilters = Boolean(
    filters.search ||
    filters.status ||
    filters.priority ||
    filters.category ||
    filters.is_overdue ||
    filters.is_escalated
  );

  return (
    <div className="min-h-screen bg-[#F4F7FA] text-[#172B3A]">
      <header className="flex items-center justify-between border-b bg-white px-4 py-4 shadow-xs sm:px-6">
        <div>
          <p className="text-xs font-semibold uppercase tracking-widest text-[#176B4D]">Officer Portal</p>
          <h1 className="mt-1 text-xl font-bold text-[#102C46]">Assigned Grievances & Resolution Hub</h1>
        </div>
        <div className="flex items-center gap-3">
          <div className="hidden text-right sm:block">
            <p className="text-sm font-semibold">{user?.full_name}</p>
            <p className="text-xs text-slate-500">{user?.email}</p>
          </div>
          <UserRound className="text-[#176B4D]" size={22} />
          <button
            onClick={() => {
              logout();
              navigate("/login", { replace: true });
            }}
            className="flex items-center gap-1 rounded-lg border px-3 py-2 text-xs font-semibold text-rose-600 hover:bg-rose-50"
          >
            <LogOut size={14} />
            <span className="hidden sm:inline">Sign out</span>
          </button>
        </div>
      </header>

      <main className="mx-auto max-w-7xl space-y-6 p-4 sm:p-6 lg:p-8">
        {/* Metric Cards */}
        <section className="grid grid-cols-2 gap-3 lg:grid-cols-4">
          {cards.map(([label, key, Icon]) => (
            <article key={key} className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-slate-500">{label}</span>
                <Icon size={18} className="text-[#176B4D]" />
              </div>
              <p className="mt-3 text-2xl font-bold text-[#102C46]">{loading ? "—" : stats?.[key] || 0}</p>
            </article>
          ))}
        </section>

        {/* Complaints List Section */}
        <section className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-xs">
          {/* Search & Filter Header */}
          <div className="flex flex-col gap-3 border-b border-slate-100 p-4 lg:flex-row lg:items-center">
            <label className="flex h-10 flex-1 items-center gap-2 rounded-xl border border-slate-200 px-3 text-slate-400 focus-within:border-[#176B4D]">
              <Search size={16} />
              <input
                value={filters.search}
                onChange={(event) => update("search", event.target.value)}
                placeholder="Search assigned complaints by ID, title, description, category, or location..."
                className="flex-1 text-sm outline-none text-[#102C46] placeholder-slate-400"
              />
              {filters.search && (
                <button onClick={() => update("search", "")} className="text-slate-400 hover:text-slate-600">
                  <X size={14} />
                </button>
              )}
            </label>

            <div className="flex flex-wrap items-center gap-2">
              <select
                value={filters.status}
                onChange={(event) => update("status", event.target.value)}
                className="h-10 rounded-xl border border-slate-200 px-3 text-xs font-medium text-slate-700 bg-white"
              >
                <option value="">All Statuses</option>
                <option value="Submitted">Submitted</option>
                <option value="Pending">Pending</option>
                <option value="In Progress">In Progress</option>
                <option value="Resolved">Resolved</option>
                <option value="Rejected">Rejected</option>
              </select>

              <select
                value={filters.priority}
                onChange={(event) => update("priority", event.target.value)}
                className="h-10 rounded-xl border border-slate-200 px-3 text-xs font-medium text-slate-700 bg-white"
              >
                <option value="">All Priorities</option>
                <option value="Critical">Critical</option>
                <option value="High">High</option>
                <option value="Normal">Normal</option>
                <option value="Medium">Medium</option>
                <option value="Low">Low</option>
              </select>

              <select
                value={filters.sort}
                onChange={(event) => update("sort", event.target.value)}
                className="h-10 rounded-xl border border-slate-200 px-3 text-xs font-medium text-slate-700 bg-white"
              >
                <option value="newest">Newest First</option>
                <option value="oldest">Oldest First</option>
                <option value="priority">Highest Priority</option>
                <option value="recently_updated">Recently Updated</option>
                <option value="unresolved_first">Unresolved First</option>
              </select>

              <button
                type="button"
                onClick={() => setShowAdvanced(!showAdvanced)}
                className={`flex h-10 items-center gap-1.5 rounded-xl border px-3 text-xs font-semibold transition ${
                  showAdvanced || hasActiveFilters
                    ? "bg-[#176B4D]/10 border-[#176B4D] text-[#176B4D]"
                    : "border-slate-200 text-slate-600 hover:bg-slate-50"
                }`}
              >
                <Filter size={14} />
                More Filters
              </button>
            </div>
          </div>

          {/* Advanced Filter Sub-Tray */}
          {showAdvanced && (
            <div className="p-4 bg-slate-50/70 border-b border-slate-100 flex flex-wrap items-center gap-4 text-xs">
              <div>
                <label className="font-semibold text-slate-600 mr-2">Category:</label>
                <select
                  value={filters.category}
                  onChange={(e) => update("category", e.target.value)}
                  className="h-8 rounded-lg border border-slate-200 bg-white px-2 text-xs"
                >
                  <option value="">All Categories</option>
                  {categories.map((c) => (
                    <option key={c} value={c}>{c}</option>
                  ))}
                </select>
              </div>

              <label className="flex items-center gap-1.5 cursor-pointer font-medium text-slate-700">
                <input
                  type="checkbox"
                  checked={filters.is_overdue === "true"}
                  onChange={(e) => update("is_overdue", e.target.checked ? "true" : "")}
                  className="rounded border-slate-300 text-[#176B4D]"
                />
                <span className="inline-flex items-center gap-1 text-rose-700 bg-rose-50 px-2 py-0.5 rounded border border-rose-200 text-[11px]">
                  <Clock size={11} /> Overdue SLA Breached
                </span>
              </label>

              <label className="flex items-center gap-1.5 cursor-pointer font-medium text-slate-700">
                <input
                  type="checkbox"
                  checked={filters.is_escalated === "true"}
                  onChange={(e) => update("is_escalated", e.target.checked ? "true" : "")}
                  className="rounded border-slate-300 text-[#176B4D]"
                />
                <span className="inline-flex items-center gap-1 text-amber-800 bg-amber-50 px-2 py-0.5 rounded border border-amber-200 text-[11px]">
                  <Flame size={11} /> Escalated Complaints
                </span>
              </label>

              {hasActiveFilters && (
                <button onClick={clearFilters} className="ml-auto text-xs font-semibold text-rose-600 hover:underline">
                  Reset filters
                </button>
              )}
            </div>
          )}

          {/* Table / List */}
          {loading ? (
            <div className="space-y-3 p-5">
              {[1, 2, 3, 4].map((i) => (
                <div key={i} className="h-14 animate-pulse rounded-xl bg-slate-100" />
              ))}
            </div>
          ) : error ? (
            <div className="p-10 text-center text-rose-600">
              <p>{error}</p>
              <button onClick={load} className="mt-3 rounded-lg bg-rose-50 px-3 py-1.5 text-xs font-semibold">
                Retry loading
              </button>
            </div>
          ) : data.items.length === 0 ? (
            <div className="p-12 text-center">
              <AlertTriangle size={32} className="mx-auto text-slate-300" />
              <h3 className="mt-2 text-sm font-bold text-[#102C46]">No assigned complaints found</h3>
              <p className="mt-1 text-xs text-slate-500">
                There are no complaints matching your current filters.
              </p>
              {hasActiveFilters && (
                <button onClick={clearFilters} className="mt-3 text-xs font-semibold text-[#176B4D] hover:underline">
                  Clear filters
                </button>
              )}
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 text-[11px] font-bold uppercase tracking-wider text-slate-400 border-b border-slate-100">
                  <tr>
                    <th className="px-4 py-3">Reference / Date</th>
                    <th className="px-4 py-3">Title & Category</th>
                    <th className="px-4 py-3">Location</th>
                    <th className="px-4 py-3">Priority</th>
                    <th className="px-4 py-3">Status & Alerts</th>
                    <th className="px-4 py-3 text-right">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {data.items.map((complaint) => (
                    <tr key={complaint.complaint_id} className="hover:bg-slate-50/60 transition">
                      <td className="px-4 py-3.5 whitespace-nowrap">
                        <p className="font-bold text-[#176B4D]">{complaint.complaint_id}</p>
                        <p className="text-[11px] text-slate-400">
                          {new Date(complaint.created_at).toLocaleDateString([], {
                            month: "short",
                            day: "numeric",
                            year: "numeric"
                          })}
                        </p>
                      </td>

                      <td className="px-4 py-3.5 max-w-sm">
                        <p className="font-semibold text-[#102C46] truncate">{complaint.title}</p>
                        <p className="text-[11px] text-slate-500">{complaint.category}</p>
                      </td>

                      <td className="px-4 py-3.5 max-w-xs truncate text-slate-600">
                        {complaint.location}
                      </td>

                      <td className="px-4 py-3.5 whitespace-nowrap">
                        <span className={`inline-block rounded-full px-2.5 py-0.5 text-[10px] border ${priorityTone[complaint.priority] || priorityTone.Normal}`}>
                          {complaint.priority || "Normal"}
                        </span>
                      </td>

                      <td className="px-4 py-3.5 whitespace-nowrap">
                        <div className="flex flex-col gap-1 items-start">
                          <span className={`inline-block rounded-full px-2.5 py-0.5 text-[10px] font-semibold border ${statusStyle[complaint.status] || "bg-slate-100 text-slate-600"}`}>
                            {complaint.status}
                          </span>

                          {complaint.is_overdue && (
                            <span className="inline-flex items-center gap-0.5 text-[9px] font-bold text-rose-700 bg-rose-50 px-1.5 py-0.2 rounded border border-rose-200">
                              <Clock size={9} /> Overdue
                            </span>
                          )}

                          {complaint.is_escalated && (
                            <span className="inline-flex items-center gap-0.5 text-[9px] font-bold text-amber-800 bg-amber-50 px-1.5 py-0.2 rounded border border-amber-200">
                              <Flame size={9} /> Escalated
                            </span>
                          )}

                          {complaint.reopen_requested && (
                            <span className="inline-flex items-center gap-0.5 text-[9px] font-bold text-indigo-700 bg-indigo-50 px-1.5 py-0.2 rounded border border-indigo-200">
                              <RotateCcw size={9} /> Reopen Req.
                            </span>
                          )}
                        </div>
                      </td>

                      <td className="px-4 py-3.5 text-right whitespace-nowrap">
                        <Link
                          to={`/officer/complaints/${complaint.complaint_id}`}
                          className="inline-flex items-center rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-[#176B4D] hover:bg-slate-50 shadow-2xs"
                        >
                          Manage
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {/* Pagination Controls */}
          {data.total > 0 && (
            <div className="flex flex-col sm:flex-row items-center justify-between border-t border-slate-100 px-5 py-3.5 text-xs text-slate-500 gap-3">
              <p>
                Showing{" "}
                <span className="font-semibold text-slate-700">
                  {(data.page - 1) * filters.page_size + 1}
                </span>{" "}
                to{" "}
                <span className="font-semibold text-slate-700">
                  {Math.min(data.page * filters.page_size, data.total)}
                </span>{" "}
                of <span className="font-semibold text-slate-700">{data.total}</span> complaints
              </p>

              <div className="flex items-center gap-1.5">
                <button
                  disabled={filters.page <= 1}
                  onClick={() => setFilters((curr) => ({ ...curr, page: curr.page - 1 }))}
                  className="flex h-8 items-center gap-1 rounded-lg border border-slate-200 px-2.5 font-semibold text-slate-600 disabled:opacity-40 hover:bg-slate-50"
                >
                  <ChevronLeft size={14} /> Previous
                </button>

                <span className="px-2 font-medium">
                  Page {data.page} of {data.pages || 1}
                </span>

                <button
                  disabled={filters.page >= data.pages}
                  onClick={() => setFilters((curr) => ({ ...curr, page: curr.page + 1 }))}
                  className="flex h-8 items-center gap-1 rounded-lg border border-slate-200 px-2.5 font-semibold text-slate-600 disabled:opacity-40 hover:bg-slate-50"
                >
                  Next <ChevronRight size={14} />
                </button>
              </div>
            </div>
          )}
        </section>
      </main>
    </div>
  );
}

export default OfficerDashboard;
