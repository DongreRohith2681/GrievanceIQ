import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  CheckCircle2,
  Clock3,
  FileText,
  LoaderCircle,
  ShieldCheck,
  Users,
  XCircle,
  AlertTriangle,
  Flame,
  ArrowRight,
  TrendingUp,
  Building2,
  Calendar,
  RotateCw
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  Pie,
  PieChart,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  Legend
} from "recharts";
import toast from "react-hot-toast";
import {
  getAdminDashboardStats,
  getRecentComplaints,
  getAdminAnalyticsSummary,
  getAdminDepartmentDistribution,
  getAdminResolutionPerformance,
  getAdminOfficerPerformance,
  getAdminAnalyticsMonthlyTrends,
  getCategoryDistribution,
  getStatusDistribution
} from "../../services/admin";

const STATUS_COLORS = {
  Submitted: "#f59e0b",
  Pending: "#f59e0b",
  "Under Review": "#8b5cf6",
  Assigned: "#6366f1",
  "In Progress": "#3b82f6",
  Resolved: "#10b981",
  Closed: "#059669",
  Rejected: "#ef4444"
};

const PIE_COLORS = ["#3b82f6", "#10b981", "#f59e0b", "#8b5cf6", "#ec4899", "#6366f1", "#14b8a6"];

function AdminDashboard() {
  const [summary, setSummary] = useState(null);
  const [statusDist, setStatusDist] = useState([]);
  const [deptDist, setDeptDist] = useState([]);
  const [catDist, setCatDist] = useState([]);
  const [trends, setTrends] = useState([]);
  const [perf, setPerf] = useState(null);
  const [officers, setOfficers] = useState([]);
  const [recent, setRecent] = useState([]);
  const [monthsRange, setMonthsRange] = useState(6);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [
        sumData,
        statusData,
        deptData,
        catData,
        trendData,
        perfData,
        offData,
        recentData
      ] = await Promise.all([
        getAdminAnalyticsSummary(),
        getStatusDistribution(),
        getAdminDepartmentDistribution(),
        getCategoryDistribution(),
        getAdminAnalyticsMonthlyTrends(monthsRange),
        getAdminResolutionPerformance(),
        getAdminOfficerPerformance(),
        getRecentComplaints()
      ]);

      setSummary(sumData);
      setStatusDist(statusData);
      setDeptDist(deptData);
      setCatDist(catData);
      setTrends(trendData);
      setPerf(perfData);
      setOfficers(offData);
      setRecent(recentData);
    } catch (requestError) {
      const message = requestError.response?.data?.detail || "Unable to load analytics dashboard.";
      setError(message);
      toast.error(message);
    } finally {
      setLoading(false);
    }
  }, [monthsRange]);

  useEffect(() => {
    load();
  }, [load]);

  if (error) {
    return (
      <section className="rounded-2xl border border-rose-200 bg-rose-50 p-8 text-center text-rose-700">
        <p>{error}</p>
        <button
          type="button"
          onClick={load}
          className="mt-4 rounded-lg bg-[#176B4D] px-4 py-2 text-sm font-semibold text-white"
        >
          Retry
        </button>
      </section>
    );
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <header className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.15em] text-[#176B4D]">Administration</p>
          <h1 className="mt-1 text-3xl font-bold tracking-tight text-[#102C46]">Platform Analytics & Overview</h1>
          <p className="mt-1 text-sm text-slate-500">Real-time metrics, department workload, and resolution performance.</p>
        </div>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={load}
            disabled={loading}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 shadow-xs hover:bg-slate-50 disabled:opacity-50"
          >
            <RotateCw size={14} className={loading ? "animate-spin" : ""} />
            Refresh Data
          </button>
        </div>
      </header>

      {/* Top Section - Metric Cards */}
      <section className="grid grid-cols-2 gap-3 sm:grid-cols-4 lg:grid-cols-8">
        <article className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
          <FileText className="text-[#102C46]" size={18} />
          <p className="mt-3 text-2xl font-bold text-[#102C46]">{loading ? "—" : summary?.total_complaints}</p>
          <p className="text-[11px] font-semibold text-slate-500">Total</p>
        </article>
        
        <article className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
          <Clock3 className="text-amber-600" size={18} />
          <p className="mt-3 text-2xl font-bold text-amber-700">{loading ? "—" : summary?.pending_complaints}</p>
          <p className="text-[11px] font-semibold text-slate-500">Pending</p>
        </article>

        <article className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
          <Users className="text-indigo-600" size={18} />
          <p className="mt-3 text-2xl font-bold text-indigo-700">{loading ? "—" : summary?.assigned_complaints}</p>
          <p className="text-[11px] font-semibold text-slate-500">Assigned</p>
        </article>

        <article className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
          <LoaderCircle className="text-blue-600" size={18} />
          <p className="mt-3 text-2xl font-bold text-blue-700">{loading ? "—" : summary?.in_progress_complaints}</p>
          <p className="text-[11px] font-semibold text-slate-500">In Progress</p>
        </article>

        <article className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
          <CheckCircle2 className="text-emerald-600" size={18} />
          <p className="mt-3 text-2xl font-bold text-emerald-700">{loading ? "—" : summary?.resolved_complaints}</p>
          <p className="text-[11px] font-semibold text-slate-500">Resolved</p>
        </article>

        <article className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
          <ShieldCheck className="text-emerald-800" size={18} />
          <p className="mt-3 text-2xl font-bold text-emerald-900">{loading ? "—" : summary?.closed_complaints}</p>
          <p className="text-[11px] font-semibold text-slate-500">Closed</p>
        </article>

        <article className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
          <AlertTriangle className="text-orange-600" size={18} />
          <p className="mt-3 text-2xl font-bold text-orange-700">{loading ? "—" : summary?.high_priority_complaints}</p>
          <p className="text-[11px] font-semibold text-slate-500">High Prio</p>
        </article>

        <article className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
          <Flame className="text-rose-600" size={18} />
          <p className="mt-3 text-2xl font-bold text-rose-700">{loading ? "—" : summary?.critical_priority_complaints}</p>
          <p className="text-[11px] font-semibold text-slate-500">Critical</p>
        </article>
      </section>

      {/* Middle Section - Status, Department, Category Charts */}
      <div className="grid gap-6 lg:grid-cols-3">
        {/* Status Distribution */}
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs flex flex-col justify-between">
          <div>
            <h2 className="font-bold text-[#102C46]">Complaint Status Distribution</h2>
            <p className="text-xs text-slate-500">Proportions across active lifecycle states.</p>
          </div>
          <div className="h-64 mt-4">
            {!loading && statusDist.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={statusDist}
                    dataKey="count"
                    nameKey="status"
                    cx="50%"
                    cy="50%"
                    innerRadius={55}
                    outerRadius={80}
                    paddingAngle={3}
                  >
                    {statusDist.map((entry, index) => (
                      <Cell
                        key={`cell-${index}`}
                        fill={STATUS_COLORS[entry.status] || PIE_COLORS[index % PIE_COLORS.length]}
                      />
                    ))}
                  </Pie>
                  <Tooltip />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex h-full items-center justify-center text-xs text-slate-400">No data</div>
            )}
          </div>
        </section>

        {/* Department Distribution */}
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs flex flex-col justify-between lg:col-span-2">
          <div>
            <h2 className="font-bold text-[#102C46]">Department Workload Breakdown</h2>
            <p className="text-xs text-slate-500">Active and resolved load distribution per municipal department.</p>
          </div>
          <div className="h-64 mt-4">
            {!loading && deptDist.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={deptDist} margin={{ bottom: 25 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                  <XAxis
                    dataKey="department"
                    angle={-15}
                    textAnchor="end"
                    interval={0}
                    tick={{ fontSize: 10 }}
                  />
                  <YAxis allowDecimals={false} />
                  <Tooltip />
                  <Legend wrapperStyle={{ paddingTop: "10px" }} />
                  <Bar dataKey="pending" name="Pending" fill="#f59e0b" stackId="a" />
                  <Bar dataKey="in_progress" name="In Progress" fill="#3b82f6" stackId="a" />
                  <Bar dataKey="resolved" name="Resolved" fill="#10b981" stackId="a" />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex h-full items-center justify-center text-xs text-slate-400">No data</div>
            )}
          </div>
        </section>
      </div>

      {/* Bottom Section - Category Bar Chart and Monthly Trends */}
      <div className="grid gap-6 xl:grid-cols-2">
        {/* Category Breakdown */}
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
          <h2 className="font-bold text-[#102C46]">Complaints by Category</h2>
          <p className="text-xs text-slate-500">Distribution across standardized complaint types.</p>
          <div className="h-64 mt-4">
            {!loading && catDist.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={catDist}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                  <XAxis dataKey="category" angle={-20} textAnchor="end" interval={0} tick={{ fontSize: 10 }} height={50} />
                  <YAxis allowDecimals={false} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#102C46" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex h-full items-center justify-center text-xs text-slate-400">No data</div>
            )}
          </div>
        </section>

        {/* Monthly Submission vs Resolution Trends */}
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="font-bold text-[#102C46]">Monthly Volume & Resolution Trends</h2>
              <p className="text-xs text-slate-500">Comparing submitted complaints against resolution velocity.</p>
            </div>
            <select
              value={monthsRange}
              onChange={(e) => setMonthsRange(Number(e.target.value))}
              className="h-8 rounded-lg border bg-white px-2 text-xs font-semibold text-slate-600 outline-none"
            >
              <option value={3}>Last 3 Months</option>
              <option value={6}>Last 6 Months</option>
              <option value={12}>Last 12 Months</option>
            </select>
          </div>
          <div className="h-64 mt-4">
            {!loading && trends.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={trends}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                  <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                  <YAxis allowDecimals={false} />
                  <Tooltip />
                  <Legend />
                  <Line type="monotone" dataKey="submitted" name="Submitted" stroke="#3b82f6" strokeWidth={2.5} dot={{ r: 3 }} />
                  <Line type="monotone" dataKey="resolved" name="Resolved" stroke="#10b981" strokeWidth={2.5} dot={{ r: 3 }} />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex h-full items-center justify-center text-xs text-slate-400">No data</div>
            )}
          </div>
        </section>
      </div>

      {/* Resolution & Officer Performance Section */}
      <div className="grid gap-6 xl:grid-cols-3">
        {/* Resolution Performance Cards */}
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs flex flex-col justify-between">
          <div>
            <h2 className="font-bold text-[#102C46]">Resolution Performance</h2>
            <p className="text-xs text-slate-500">System efficiency and turnaround times.</p>
          </div>
          <div className="mt-4 space-y-3">
            <div className="rounded-xl border border-slate-100 bg-slate-50/60 p-3.5 flex justify-between items-center">
              <div>
                <p className="text-xs font-semibold text-slate-500">Resolution Rate</p>
                <p className="text-xl font-bold text-emerald-700">{loading ? "—" : `${perf?.resolution_percentage}%`}</p>
              </div>
              <CheckCircle2 className="text-emerald-600" size={24} />
            </div>

            <div className="rounded-xl border border-slate-100 bg-slate-50/60 p-3.5 flex justify-between items-center">
              <div>
                <p className="text-xs font-semibold text-slate-500">Average Resolution Time</p>
                <p className="text-xl font-bold text-[#102C46]">
                  {loading ? "—" : `${perf?.average_resolution_hours} hrs`}
                </p>
              </div>
              <Clock3 className="text-blue-600" size={24} />
            </div>

            <div className="rounded-xl border border-slate-100 bg-slate-50/60 p-3.5 flex justify-between items-center">
              <div>
                <p className="text-xs font-semibold text-slate-500">Fastest Resolution</p>
                <p className="text-xl font-bold text-indigo-700">
                  {loading ? "—" : `${perf?.fastest_resolution_hours} hrs`}
                </p>
              </div>
              <TrendingUp className="text-indigo-600" size={24} />
            </div>

            <div className="rounded-xl border border-slate-100 bg-slate-50/60 p-3.5 flex justify-between items-center">
              <div>
                <p className="text-xs font-semibold text-slate-500">Overdue Complaints (&gt;72h)</p>
                <p className="text-xl font-bold text-rose-700">
                  {loading ? "—" : perf?.overdue_complaints}
                </p>
              </div>
              <AlertTriangle className="text-rose-600" size={24} />
            </div>
          </div>
        </section>

        {/* Officer Performance Table */}
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs xl:col-span-2">
          <h2 className="font-bold text-[#102C46]">Officer Workload & Resolution Metrics</h2>
          <p className="text-xs text-slate-500">Performance across assigned municipal officers.</p>
          <div className="mt-4 overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="border-b text-slate-400 uppercase font-semibold">
                <tr>
                  <th className="pb-2.5">Officer</th>
                  <th className="pb-2.5">Assigned</th>
                  <th className="pb-2.5">In Progress</th>
                  <th className="pb-2.5">Resolved</th>
                  <th className="pb-2.5">Avg Turnaround</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {officers.map((off) => (
                  <tr key={off.officer_id} className="hover:bg-slate-50/60">
                    <td className="py-2.5">
                      <p className="font-bold text-[#102C46]">{off.officer_name}</p>
                      <p className="text-[11px] text-slate-400">{off.officer_email}</p>
                    </td>
                    <td className="py-2.5 font-semibold text-slate-700">{off.assigned_complaints}</td>
                    <td className="py-2.5 font-semibold text-blue-700">{off.in_progress_complaints}</td>
                    <td className="py-2.5 font-semibold text-emerald-700">{off.resolved_complaints}</td>
                    <td className="py-2.5 text-slate-600">
                      {off.average_resolution_hours > 0 ? `${off.average_resolution_hours} hrs` : "N/A"}
                    </td>
                  </tr>
                ))}
                {!officers.length && (
                  <tr>
                    <td colSpan={5} className="py-6 text-center text-slate-400">
                      No active officers found.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>
      </div>

      {/* Recent Activity Table */}
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
        <div className="flex items-center justify-between">
          <h2 className="font-bold text-[#102C46]">Recent Submissions</h2>
          <Link to="/admin/complaints" className="text-xs font-semibold text-[#176B4D] hover:underline flex items-center gap-1">
            View All Complaints <ArrowRight size={13} />
          </Link>
        </div>
        {loading ? (
          <div className="mt-4 h-32 animate-pulse rounded-xl bg-slate-100" />
        ) : (
          <div className="mt-4 overflow-x-auto">
            <table className="w-full min-w-[700px] text-left text-xs">
              <thead className="text-[11px] uppercase text-slate-400 border-b">
                <tr>
                  <th className="pb-2.5">ID</th>
                  <th className="pb-2.5">Title</th>
                  <th className="pb-2.5">Category</th>
                  <th className="pb-2.5">Citizen</th>
                  <th className="pb-2.5">Status</th>
                  <th className="pb-2.5">Date</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {recent.map((complaint) => (
                  <tr key={complaint.complaint_id} className="hover:bg-slate-50/60">
                    <td className="py-2.5 font-bold text-[#176B4D]">{complaint.complaint_id}</td>
                    <td className="py-2.5 font-medium text-slate-800">{complaint.title}</td>
                    <td className="py-2.5 text-slate-600">{complaint.category}</td>
                    <td className="py-2.5 text-slate-600">{complaint.citizen_name}</td>
                    <td className="py-2.5">
                      <span className="rounded-md bg-slate-100 px-2 py-0.5 text-[11px] font-semibold text-slate-700">
                        {complaint.status}
                      </span>
                    </td>
                    <td className="py-2.5 text-slate-500">
                      {new Date(complaint.created_at).toLocaleDateString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}

export default AdminDashboard;
