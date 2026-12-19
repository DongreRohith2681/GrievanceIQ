import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Search,
  Filter,
  ChevronLeft,
  ChevronRight,
  AlertTriangle,
  Flame,
  RotateCcw,
  Clock,
  ArrowUpDown,
  Building2,
  Calendar,
  X
} from "lucide-react";
import toast from "react-hot-toast";
import { getAdminComplaints, getAdminOfficers } from "../../services/admin";

const statuses = ["Submitted", "Pending", "Under Review", "Assigned", "In Progress", "Resolved", "Closed", "Rejected"];
const priorities = ["Critical", "High", "Normal", "Medium", "Low"];
const departments = [
  "Roads & Infrastructure Department",
  "Water Supply & Sewage Board",
  "Sanitation & Waste Management",
  "Electrical & Streetlighting Department",
  "Public Safety & Municipal Enforcement",
  "General Municipal Services"
];

const statusTone = {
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

function AdminComplaints() {
  const [query, setQuery] = useState({
    search: "",
    status: "",
    priority: "",
    department: "",
    category: "",
    officer_id: "",
    submitted_from: "",
    submitted_to: "",
    is_overdue: "",
    is_escalated: "",
    reopen_requested: "",
    sort: "newest",
    page: 1,
    page_size: 15
  });

  const [data, setData] = useState({ items: [], total: 0, pages: 0, page: 1 });
  const [officers, setOfficers] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [showAdvancedFilters, setShowAdvancedFilters] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const params = {};
      Object.entries(query).forEach(([k, v]) => {
        if (v !== "" && v !== null && v !== undefined) {
          if (k === "officer_id") {
            params[k] = Number(v);
          } else if (k === "is_overdue" || k === "is_escalated" || k === "reopen_requested") {
            params[k] = v === "true";
          } else {
            params[k] = v;
          }
        }
      });

      const result = await getAdminComplaints(params);
      setData(result);
      if (result.items) {
        setCategories((curr) => [...new Set([...curr, ...result.items.map((i) => i.category)])]);
      }
    } catch (err) {
      const msg = err.response?.data?.detail || "Unable to load complaints.";
      setError(msg);
      toast.error(msg);
    } finally {
      setLoading(false);
    }
  }, [query]);

  useEffect(() => {
    load();
  }, [load]);

  useEffect(() => {
    getAdminOfficers().then((res) => {
      setOfficers(res.items || []);
    }).catch(() => {});
  }, []);

  const update = (key, value) => {
    setQuery((curr) => ({ ...curr, [key]: value, page: 1 }));
  };

  const clearFilters = () => {
    setQuery({
      search: "",
      status: "",
      priority: "",
      department: "",
      category: "",
      officer_id: "",
      submitted_from: "",
      submitted_to: "",
      is_overdue: "",
      is_escalated: "",
      reopen_requested: "",
      sort: "newest",
      page: 1,
      page_size: 15
    });
  };

  const hasActiveFilters = Boolean(
    query.search ||
    query.status ||
    query.priority ||
    query.department ||
    query.category ||
    query.officer_id ||
    query.submitted_from ||
    query.submitted_to ||
    query.is_overdue ||
    query.is_escalated ||
    query.reopen_requested
  );

  return (
    <div className="space-y-6">
      <header className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.15em] text-[#176B4D]">Administration</p>
          <h1 className="mt-1 text-3xl font-bold text-[#102C46]">All Complaints</h1>
          <p className="mt-1 text-sm text-slate-500">
            Search, filter, monitor SLAs, and manage grievance lifecycles across municipal departments.
          </p>
        </div>
        <Link to="/admin/dashboard" className="text-sm font-semibold text-[#176B4D] hover:underline">
          Back to analytics dashboard
        </Link>
      </header>

      {/* Main Filter and Search Bar */}
      <section className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-xs">
        <div className="p-4 border-b border-slate-100 flex flex-col gap-3 lg:flex-row lg:items-center">
          {/* Advanced Search */}
          <label className="flex h-10 flex-1 items-center gap-2 rounded-xl border border-slate-200 bg-white px-3 text-slate-400 focus-within:border-[#176B4D] focus-within:ring-1 focus-within:ring-[#176B4D]">
            <Search size={16} />
            <input
              value={query.search}
              onChange={(e) => update("search", e.target.value)}
              placeholder="Search by ID, title, description, category, department, citizen or officer..."
              className="min-w-0 flex-1 text-sm text-[#102C46] placeholder-slate-400 outline-none"
            />
            {query.search && (
              <button onClick={() => update("search", "")} className="text-slate-400 hover:text-slate-600">
                <X size={14} />
              </button>
            )}
          </label>

          {/* Quick Filters */}
          <div className="flex flex-wrap items-center gap-2">
            <select
              value={query.status}
              onChange={(e) => update("status", e.target.value)}
              className="h-10 rounded-xl border border-slate-200 bg-white px-3 text-xs font-medium text-slate-700"
            >
              <option value="">All Statuses</option>
              {statuses.map((st) => (
                <option key={st} value={st}>{st}</option>
              ))}
            </select>

            <select
              value={query.priority}
              onChange={(e) => update("priority", e.target.value)}
              className="h-10 rounded-xl border border-slate-200 bg-white px-3 text-xs font-medium text-slate-700"
            >
              <option value="">All Priorities</option>
              {priorities.map((p) => (
                <option key={p} value={p}>{p}</option>
              ))}
            </select>

            <select
              value={query.sort}
              onChange={(e) => update("sort", e.target.value)}
              className="h-10 rounded-xl border border-slate-200 bg-white px-3 text-xs font-medium text-slate-700"
            >
              <option value="newest">Newest First</option>
              <option value="oldest">Oldest First</option>
              <option value="priority">Highest Priority</option>
              <option value="recently_updated">Recently Updated</option>
              <option value="unresolved_first">Unresolved First</option>
            </select>

            <button
              onClick={() => setShowAdvancedFilters(!showAdvancedFilters)}
              className={`h-10 flex items-center gap-1.5 px-3 rounded-xl border text-xs font-semibold transition ${
                showAdvancedFilters || hasActiveFilters
                  ? "bg-[#176B4D]/10 border-[#176B4D] text-[#176B4D]"
                  : "border-slate-200 text-slate-600 hover:bg-slate-50"
              }`}
            >
              <Filter size={14} />
              Filters
              {hasActiveFilters && (
                <span className="flex h-4 w-4 items-center justify-center rounded-full bg-[#176B4D] text-[10px] text-white">
                  !
                </span>
              )}
            </button>
          </div>
        </div>

        {/* Collapsible Advanced Filters Tray */}
        {showAdvancedFilters && (
          <div className="p-4 bg-slate-50/70 border-b border-slate-100 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 text-xs">
            <div>
              <label className="font-semibold text-slate-600 mb-1 block">Department</label>
              <select
                value={query.department}
                onChange={(e) => update("department", e.target.value)}
                className="w-full h-9 rounded-lg border border-slate-200 bg-white px-2.5 text-xs text-slate-700"
              >
                <option value="">All Departments</option>
                {departments.map((d) => (
                  <option key={d} value={d}>{d}</option>
                ))}
              </select>
            </div>

            <div>
              <label className="font-semibold text-slate-600 mb-1 block">Assigned Officer</label>
              <select
                value={query.officer_id}
                onChange={(e) => update("officer_id", e.target.value)}
                className="w-full h-9 rounded-lg border border-slate-200 bg-white px-2.5 text-xs text-slate-700"
              >
                <option value="">All Officers</option>
                <option value="0">Unassigned Only</option>
                {officers.map((off) => (
                  <option key={off.id} value={off.id}>{off.full_name} ({off.email})</option>
                ))}
              </select>
            </div>

            <div>
              <label className="font-semibold text-slate-600 mb-1 block">Submitted From</label>
              <input
                type="date"
                value={query.submitted_from}
                onChange={(e) => update("submitted_from", e.target.value)}
                className="w-full h-9 rounded-lg border border-slate-200 bg-white px-2.5 text-xs text-slate-700"
              />
            </div>

            <div>
              <label className="font-semibold text-slate-600 mb-1 block">Submitted To</label>
              <input
                type="date"
                value={query.submitted_to}
                onChange={(e) => update("submitted_to", e.target.value)}
                className="w-full h-9 rounded-lg border border-slate-200 bg-white px-2.5 text-xs text-slate-700"
              />
            </div>

            {/* Special Filter Badges */}
            <div className="sm:col-span-2 lg:col-span-4 flex flex-wrap items-center gap-3 pt-2">
              <label className="flex items-center gap-2 cursor-pointer font-medium text-slate-700">
                <input
                  type="checkbox"
                  checked={query.is_overdue === "true"}
                  onChange={(e) => update("is_overdue", e.target.checked ? "true" : "")}
                  className="rounded border-slate-300 text-[#176B4D] focus:ring-[#176B4D]"
                />
                <span className="inline-flex items-center gap-1 text-rose-700 bg-rose-50 px-2 py-0.5 rounded-md border border-rose-200">
                  <Clock size={12} /> Overdue SLA Breached
                </span>
              </label>

              <label className="flex items-center gap-2 cursor-pointer font-medium text-slate-700">
                <input
                  type="checkbox"
                  checked={query.is_escalated === "true"}
                  onChange={(e) => update("is_escalated", e.target.checked ? "true" : "")}
                  className="rounded border-slate-300 text-[#176B4D] focus:ring-[#176B4D]"
                />
                <span className="inline-flex items-center gap-1 text-amber-800 bg-amber-50 px-2 py-0.5 rounded-md border border-amber-200">
                  <Flame size={12} /> Escalated Complaints
                </span>
              </label>

              <label className="flex items-center gap-2 cursor-pointer font-medium text-slate-700">
                <input
                  type="checkbox"
                  checked={query.reopen_requested === "true"}
                  onChange={(e) => update("reopen_requested", e.target.checked ? "true" : "")}
                  className="rounded border-slate-300 text-[#176B4D] focus:ring-[#176B4D]"
                />
                <span className="inline-flex items-center gap-1 text-indigo-700 bg-indigo-50 px-2 py-0.5 rounded-md border border-indigo-200">
                  <RotateCcw size={12} /> Reopening Requested
                </span>
              </label>

              {hasActiveFilters && (
                <button
                  onClick={clearFilters}
                  className="ml-auto text-xs font-semibold text-rose-600 hover:underline"
                >
                  Reset all filters
                </button>
              )}
            </div>
          </div>
        )}

        {/* Complaints Table */}
        {loading ? (
          <div className="space-y-3 p-5">
            {[1, 2, 3, 4, 5].map((i) => (
              <div key={i} className="h-14 animate-pulse rounded-xl bg-slate-100" />
            ))}
          </div>
        ) : error ? (
          <div className="p-10 text-center text-rose-600">
            <p>{error}</p>
            <button
              onClick={load}
              className="mt-3 rounded-lg bg-rose-50 px-3 py-1.5 text-xs font-semibold hover:bg-rose-100"
            >
              Retry loading
            </button>
          </div>
        ) : data.items.length === 0 ? (
          <div className="p-12 text-center">
            <AlertTriangle size={32} className="mx-auto text-slate-300" />
            <h3 className="mt-2 text-sm font-bold text-[#102C46]">No complaints found</h3>
            <p className="mt-1 text-xs text-slate-500">
              Try adjusting your search terms or clearing some filter criteria.
            </p>
            {hasActiveFilters && (
              <button
                onClick={clearFilters}
                className="mt-3 inline-flex text-xs font-semibold text-[#176B4D] hover:underline"
              >
                Clear all filters
              </button>
            )}
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 text-[11px] font-bold uppercase tracking-wider text-slate-400 border-b border-slate-100">
                <tr>
                  <th className="px-4 py-3">Reference / Date</th>
                  <th className="px-4 py-3">Complaint Title & Department</th>
                  <th className="px-4 py-3">Citizen</th>
                  <th className="px-4 py-3">Assigned Officer</th>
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

                    <td className="px-4 py-3.5 max-w-xs">
                      <p className="font-semibold text-[#102C46] truncate">{complaint.title}</p>
                      <p className="text-[11px] text-slate-500 flex items-center gap-1 mt-0.5">
                        <Building2 size={11} className="text-slate-400 shrink-0" />
                        <span className="truncate">{complaint.department_name}</span>
                      </p>
                    </td>

                    <td className="px-4 py-3.5 whitespace-nowrap">
                      <p className="font-medium text-slate-700">{complaint.citizen?.full_name || "Citizen"}</p>
                      <p className="text-[11px] text-slate-400">{complaint.citizen?.email}</p>
                    </td>

                    <td className="px-4 py-3.5 whitespace-nowrap">
                      {complaint.officer ? (
                        <div>
                          <p className="font-medium text-slate-800">{complaint.officer.full_name}</p>
                          <p className="text-[10px] text-slate-400">{complaint.officer.email}</p>
                        </div>
                      ) : (
                        <span className="inline-block rounded-md bg-slate-100 px-2 py-0.5 text-[10px] font-semibold text-slate-500">
                          Unassigned
                        </span>
                      )}
                    </td>

                    <td className="px-4 py-3.5 whitespace-nowrap">
                      <span className={`inline-block rounded-full px-2.5 py-0.5 text-[10px] border ${priorityTone[complaint.priority] || priorityTone.Normal}`}>
                        {complaint.priority || "Normal"}
                      </span>
                    </td>

                    <td className="px-4 py-3.5 whitespace-nowrap">
                      <div className="flex flex-col gap-1 items-start">
                        <span className={`inline-block rounded-full px-2.5 py-0.5 text-[10px] font-semibold border ${statusTone[complaint.status] || "bg-slate-100 text-slate-600"}`}>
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
                        to={`/admin/complaints/${complaint.complaint_id}`}
                        className="inline-flex items-center rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs font-semibold text-[#176B4D] hover:bg-slate-50 shadow-2xs"
                      >
                        View Details
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* Pagination Bar */}
        {data.total > 0 && (
          <div className="flex flex-col sm:flex-row items-center justify-between border-t border-slate-100 px-5 py-3.5 text-xs text-slate-500 gap-3">
            <p>
              Showing{" "}
              <span className="font-semibold text-slate-700">
                {(data.page - 1) * query.page_size + 1}
              </span>{" "}
              to{" "}
              <span className="font-semibold text-slate-700">
                {Math.min(data.page * query.page_size, data.total)}
              </span>{" "}
              of <span className="font-semibold text-slate-700">{data.total}</span> complaints
            </p>

            <div className="flex items-center gap-1.5">
              <button
                disabled={query.page <= 1}
                onClick={() => setQuery((curr) => ({ ...curr, page: curr.page - 1 }))}
                className="flex h-8 items-center gap-1 rounded-lg border border-slate-200 px-2.5 font-semibold text-slate-600 disabled:opacity-40 hover:bg-slate-50"
              >
                <ChevronLeft size={14} /> Previous
              </button>

              <span className="px-2 font-medium">
                Page {data.page} of {data.pages || 1}
              </span>

              <button
                disabled={query.page >= data.pages}
                onClick={() => setQuery((curr) => ({ ...curr, page: curr.page + 1 }))}
                className="flex h-8 items-center gap-1 rounded-lg border border-slate-200 px-2.5 font-semibold text-slate-600 disabled:opacity-40 hover:bg-slate-50"
              >
                Next <ChevronRight size={14} />
              </button>
            </div>
          </div>
        )}
      </section>
    </div>
  );
}

export default AdminComplaints;
