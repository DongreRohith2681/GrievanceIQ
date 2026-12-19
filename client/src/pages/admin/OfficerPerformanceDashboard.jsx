import { useCallback, useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  Users,
  UserCheck,
  FileText,
  CheckCircle2,
  Clock3,
  AlertTriangle,
  Flame,
  Search,
  Filter,
  ArrowRight,
  ShieldCheck,
  TrendingUp,
  Building2,
  RotateCcw,
  User
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  Legend
} from "recharts";
import toast from "react-hot-toast";
import {
  getOfficerPerformanceSummary,
  getOfficerPerformanceList,
  getOfficerWorkload,
  getOfficerDetails
} from "../../services/admin";

const departments = [
  "Roads & Infrastructure Department",
  "Water Supply & Sewage Board",
  "Sanitation & Waste Management",
  "Electrical & Streetlighting Department",
  "Public Safety & Municipal Enforcement",
  "General Municipal Services"
];

function OfficerPerformanceDashboard() {
  const navigate = useNavigate();
  const [summary, setSummary] = useState(null);
  const [officersTable, setOfficersTable] = useState([]);
  const [workloadData, setWorkloadData] = useState(null);
  
  // Selected officer for modal view
  const [selectedOfficerId, setSelectedOfficerId] = useState(null);
  const [officerDetails, setOfficerDetails] = useState(null);
  const [loadingDetails, setLoadingDetails] = useState(false);

  // Filters
  const [filters, setFilters] = useState({
    department: "",
    status: "",
    priority: "",
    search: ""
  });

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [sumRes, listRes, workRes] = await Promise.all([
        getOfficerPerformanceSummary(),
        getOfficerPerformanceList(filters),
        getOfficerWorkload()
      ]);
      setSummary(sumRes);
      setOfficersTable(listRes);
      setWorkloadData(workRes);
    } catch (err) {
      const msg = err.response?.data?.detail || "Unable to load officer performance metrics.";
      setError(msg);
      toast.error(msg);
    } finally {
      setLoading(false);
    }
  }, [filters]);

  useEffect(() => {
    load();
  }, [load]);

  useEffect(() => {
    if (selectedOfficerId) {
      setLoadingDetails(true);
      getOfficerDetails(selectedOfficerId)
        .then((res) => setOfficerDetails(res))
        .catch(() => toast.error("Failed to load officer details"))
        .finally(() => setLoadingDetails(false));
    } else {
      setOfficerDetails(null);
    }
  }, [selectedOfficerId]);

  return (
    <div className="space-y-6">
      <header className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.15em] text-[#176B4D]">Administration</p>
          <h1 className="mt-1 text-3xl font-bold text-[#102C46]">Officer Performance & Workload Management</h1>
          <p className="mt-1 text-sm text-slate-500">
            Monitor municipal officer workload, resolution turnaround times, and departmental output.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Link to="/admin/dashboard" className="text-sm font-semibold text-[#176B4D] hover:underline">
            General Analytics
          </Link>
          <Link to="/admin/complaints" className="text-sm font-semibold text-[#176B4D] hover:underline">
            All Complaints
          </Link>
        </div>
      </header>

      {/* TASK 1: Summary Cards */}
      {loading && !summary ? (
        <div className="grid grid-cols-2 gap-4 lg:grid-cols-6">
          {[1, 2, 3, 4, 5, 6].map((i) => (
            <div key={i} className="h-24 animate-pulse rounded-2xl bg-slate-100" />
          ))}
        </div>
      ) : (
        <section className="grid grid-cols-2 gap-4 lg:grid-cols-6">
          <article className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-500">Total Officers</span>
              <Users size={18} className="text-[#176B4D]" />
            </div>
            <p className="mt-3 text-2xl font-bold text-[#102C46]">{summary?.total_officers || 0}</p>
          </article>

          <article className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-500">Active Officers</span>
              <UserCheck size={18} className="text-emerald-600" />
            </div>
            <p className="mt-3 text-2xl font-bold text-[#102C46]">{summary?.active_officers || 0}</p>
          </article>

          <article className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-500">Assigned</span>
              <FileText size={18} className="text-indigo-600" />
            </div>
            <p className="mt-3 text-2xl font-bold text-[#102C46]">{summary?.total_assigned_complaints || 0}</p>
          </article>

          <article className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-500">Resolved</span>
              <CheckCircle2 size={18} className="text-emerald-600" />
            </div>
            <p className="mt-3 text-2xl font-bold text-[#102C46]">{summary?.total_resolved_complaints || 0}</p>
          </article>

          <article className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-500">Pending</span>
              <Clock3 size={18} className="text-amber-600" />
            </div>
            <p className="mt-3 text-2xl font-bold text-[#102C46]">{summary?.pending_complaints || 0}</p>
          </article>

          <article className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-500">Overdue</span>
              <AlertTriangle size={18} className="text-rose-600" />
            </div>
            <p className="mt-3 text-2xl font-bold text-rose-600">{summary?.overdue_complaints || 0}</p>
          </article>
        </section>
      )}

      {/* TASK 4: Workload Recommendation Banner */}
      {workloadData && (
        <section className="rounded-2xl border border-emerald-200 bg-emerald-50/70 p-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 text-xs">
          <div>
            <p className="font-bold text-emerald-900 text-sm">Optimal Assignment Recommendation</p>
            <p className="text-emerald-800 mt-0.5">
              Based on active workload and SLA tracking, the officer with the lowest active assignment load is currently available.
            </p>
          </div>
          {workloadData.recommended_officer_id ? (
            <button
              onClick={() => setSelectedOfficerId(workloadData.recommended_officer_id)}
              className="inline-flex items-center gap-1.5 rounded-lg bg-[#176B4D] px-3.5 py-2 font-bold text-white hover:bg-[#13543d] shadow-2xs shrink-0"
            >
              View Recommended Officer <ArrowRight size={14} />
            </button>
          ) : (
            <span className="text-emerald-700 font-medium">No officers currently available.</span>
          )}
        </section>
      )}

      {/* TASK 3: Charts Section */}
      <section className="grid gap-6 lg:grid-cols-2">
        {/* Assigned vs Resolved Bar Chart */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
          <h2 className="text-sm font-bold text-[#102C46] mb-4">Assigned vs Resolved Workload by Officer</h2>
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={officersTable}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                <XAxis dataKey="officer_name" stroke="#94a3b8" fontSize={11} tickLine={false} />
                <YAxis stroke="#94a3b8" fontSize={11} tickLine={false} />
                <Tooltip />
                <Legend />
                <Bar dataKey="total_assigned" name="Assigned" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                <Bar dataKey="resolved" name="Resolved" fill="#10b981" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Resolution Time Bar Chart */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
          <h2 className="text-sm font-bold text-[#102C46] mb-4">Average Resolution Time (Hours)</h2>
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={officersTable}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                <XAxis dataKey="officer_name" stroke="#94a3b8" fontSize={11} tickLine={false} />
                <YAxis stroke="#94a3b8" fontSize={11} tickLine={false} />
                <Tooltip />
                <Bar dataKey="average_resolution_time_hours" name="Avg Resolution (Hrs)" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </section>

      {/* TASK 2 & 6: Performance Table & Filters */}
      <section className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-xs">
        <div className="p-4 border-b border-slate-100 flex flex-col gap-3 lg:flex-row lg:items-center">
          <label className="flex h-10 flex-1 items-center gap-2 rounded-xl border border-slate-200 bg-white px-3 text-slate-400">
            <Search size={16} />
            <input
              value={filters.search}
              onChange={(e) => setFilters((curr) => ({ ...curr, search: e.target.value }))}
              placeholder="Search officer name or email..."
              className="min-w-0 flex-1 text-sm text-[#102C46] placeholder-slate-400 outline-none"
            />
          </label>

          <div className="flex flex-wrap items-center gap-2">
            <select
              value={filters.department}
              onChange={(e) => setFilters((curr) => ({ ...curr, department: e.target.value }))}
              className="h-10 rounded-xl border border-slate-200 bg-white px-3 text-xs font-medium text-slate-700"
            >
              <option value="">All Departments</option>
              {departments.map((d) => (
                <option key={d} value={d}>{d}</option>
              ))}
            </select>

            <select
              value={filters.priority}
              onChange={(e) => setFilters((curr) => ({ ...curr, priority: e.target.value }))}
              className="h-10 rounded-xl border border-slate-200 bg-white px-3 text-xs font-medium text-slate-700"
            >
              <option value="">All Priorities</option>
              <option value="Critical">Critical</option>
              <option value="High">High</option>
              <option value="Normal">Normal</option>
              <option value="Low">Low</option>
            </select>
          </div>
        </div>

        {loading ? (
          <div className="space-y-3 p-5">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-14 animate-pulse rounded-xl bg-slate-100" />
            ))}
          </div>
        ) : officersTable.length === 0 ? (
          <div className="p-12 text-center text-slate-500">
            <p>No officers found matching the filters.</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 text-[11px] font-bold uppercase tracking-wider text-slate-400 border-b border-slate-100">
                <tr>
                  <th className="px-4 py-3">Officer ID & Name</th>
                  <th className="px-4 py-3">Department</th>
                  <th className="px-4 py-3 text-center">Assigned</th>
                  <th className="px-4 py-3 text-center">Pending</th>
                  <th className="px-4 py-3 text-center">In Progress</th>
                  <th className="px-4 py-3 text-center">Resolved</th>
                  <th className="px-4 py-3 text-center">Overdue</th>
                  <th className="px-4 py-3 text-center">Avg Resolution Time</th>
                  <th className="px-4 py-3 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {officersTable.map((off) => (
                  <tr key={off.officer_id} className="hover:bg-slate-50/60 transition">
                    <td className="px-4 py-3.5 whitespace-nowrap">
                      <p className="font-bold text-[#102C46]">{off.officer_name}</p>
                      <p className="text-[11px] text-slate-400">{off.email}</p>
                    </td>

                    <td className="px-4 py-3.5 text-slate-600">
                      {off.department}
                    </td>

                    <td className="px-4 py-3.5 text-center font-bold text-slate-700">
                      {off.total_assigned}
                    </td>

                    <td className="px-4 py-3.5 text-center text-amber-700 font-semibold">
                      {off.pending}
                    </td>

                    <td className="px-4 py-3.5 text-center text-blue-700 font-semibold">
                      {off.in_progress}
                    </td>

                    <td className="px-4 py-3.5 text-center text-emerald-700 font-semibold">
                      {off.resolved}
                    </td>

                    <td className="px-4 py-3.5 text-center text-rose-700 font-bold">
                      {off.overdue}
                    </td>

                    <td className="px-4 py-3.5 text-center font-medium text-slate-700">
                      {off.average_resolution_time_hours} hrs
                    </td>

                    <td className="px-4 py-3.5 text-right whitespace-nowrap">
                      <button
                        onClick={() => setSelectedOfficerId(off.officer_id)}
                        className="inline-flex items-center rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs font-semibold text-[#176B4D] hover:bg-slate-50 shadow-2xs"
                      >
                        Inspect Details
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* TASK 5: Officer Details Modal / Drawer */}
      {selectedOfficerId && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="w-full max-w-2xl max-h-[90vh] overflow-y-auto rounded-2xl bg-white p-6 shadow-xl space-y-5">
            {loadingDetails || !officerDetails ? (
              <p className="py-12 text-center text-sm text-slate-500">Loading officer profile and assignments...</p>
            ) : (
              <>
                <div className="flex items-start justify-between border-b pb-4">
                  <div>
                    <p className="text-xs font-semibold uppercase text-[#176B4D]">Officer Profile</p>
                    <h2 className="text-xl font-bold text-[#102C46]">{officerDetails.officer.full_name}</h2>
                    <p className="text-xs text-slate-500">{officerDetails.officer.email} · {officerDetails.officer.phone || "No phone"}</p>
                  </div>
                  <button
                    onClick={() => setSelectedOfficerId(null)}
                    className="rounded-lg border px-2.5 py-1 text-xs font-semibold text-slate-600 hover:bg-slate-100"
                  >
                    Close
                  </button>
                </div>

                <div className="grid grid-cols-3 gap-3 text-center">
                  <div className="rounded-xl border bg-slate-50 p-3">
                    <p className="text-[10px] font-semibold text-slate-400 uppercase">Assigned</p>
                    <p className="text-lg font-bold text-[#102C46]">{officerDetails.stats.total_assigned}</p>
                  </div>
                  <div className="rounded-xl border bg-slate-50 p-3">
                    <p className="text-[10px] font-semibold text-slate-400 uppercase">Resolved</p>
                    <p className="text-lg font-bold text-emerald-600">{officerDetails.stats.resolved}</p>
                  </div>
                  <div className="rounded-xl border bg-slate-50 p-3">
                    <p className="text-[10px] font-semibold text-slate-400 uppercase">Avg Turnaround</p>
                    <p className="text-lg font-bold text-violet-600">{officerDetails.stats.avg_resolution_hours} hrs</p>
                  </div>
                </div>

                <div>
                  <h3 className="text-xs font-bold text-[#102C46] uppercase mb-2">Assigned Complaints History</h3>
                  {officerDetails.complaints.length === 0 ? (
                    <p className="text-xs text-slate-500 py-4 text-center">No complaints currently assigned to this officer.</p>
                  ) : (
                    <div className="max-h-64 overflow-y-auto divide-y divide-slate-100 border rounded-xl">
                      {officerDetails.complaints.map((c) => (
                        <div key={c.complaint_id} className="p-3 flex items-center justify-between text-xs hover:bg-slate-50">
                          <div>
                            <p className="font-bold text-[#176B4D]">{c.complaint_id} - {c.title}</p>
                            <p className="text-[11px] text-slate-400">{c.category} · Priority: {c.priority}</p>
                          </div>
                          <div className="flex items-center gap-2">
                            <span className="font-semibold px-2 py-0.5 rounded bg-slate-100 text-slate-700">{c.status}</span>
                            <Link
                              to={`/admin/complaints/${c.complaint_id}`}
                              className="text-xs font-semibold text-[#176B4D] hover:underline"
                            >
                              View
                            </Link>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

export default OfficerPerformanceDashboard;
