import { useCallback, useEffect, useState } from "react";
import { useOutletContext } from "react-router-dom";
import ActivityTimeline from "../../components/dashboard/ActivityTimeline";
import QuickActions from "../../components/dashboard/QuickActions";
import RecentComplaints from "../../components/dashboard/RecentComplaints";
import StatsOverview from "../../components/dashboard/StatsOverview";
import WelcomeSection from "../../components/dashboard/WelcomeSection";
import { getDashboardStats, getRecentComplaints } from "../../services/complaints";

function CitizenDashboard() {
  const { searchQuery, setSearchQuery } = useOutletContext();
  const [stats, setStats] = useState(null);
  const [complaints, setComplaints] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadDashboard = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [statsData, recentData] = await Promise.all([getDashboardStats(), getRecentComplaints()]);
      setStats(statsData);
      setComplaints(recentData.map((complaint) => ({ ...complaint, id: complaint.complaint_id, date: complaint.created_at })));
    } catch (requestError) {
      setError(requestError.response?.data?.detail || "Unable to load your dashboard.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { loadDashboard(); }, [loadDashboard]);

  return (
    <div className="dashboard-enter space-y-7">
      <WelcomeSection />
      {error && <section role="alert" className="rounded-2xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700"><div className="flex flex-wrap items-center justify-between gap-3"><span>{error}</span><button type="button" onClick={loadDashboard} className="rounded-lg bg-white px-3 py-1.5 text-xs font-semibold text-rose-700 shadow-sm">Retry</button></div></section>}
      <StatsOverview statsData={stats} loading={loading} />
      <QuickActions />
      <div className="grid min-w-0 gap-5 2xl:grid-cols-[minmax(0,1fr)_360px]">
        {loading ? <div className="h-64 animate-pulse rounded-2xl bg-slate-200" /> : complaints.length ? <RecentComplaints complaints={complaints} searchValue={searchQuery} onSearchChange={setSearchQuery} /> : <section className="rounded-2xl border border-slate-200 bg-white p-10 text-center"><h2 className="text-lg font-bold text-[#102C46]">No complaints yet</h2><p className="mt-2 text-sm text-slate-500">Submit your first civic issue to start tracking progress.</p></section>}
        <ActivityTimeline />
      </div>
      <style>{`.dashboard-enter { animation: dashboard-enter .45s ease-out both; } @keyframes dashboard-enter { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }`}</style>
    </div>
  );
}

export default CitizenDashboard;
