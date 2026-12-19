import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import toast from "react-hot-toast";
import API from "../../services/api";
import { ArrowLeft, CalendarDays, MapPin, Tag, RotateCcw, CheckCircle2, Clock } from "lucide-react";
import { formatComplaintDate } from "../../data/citizenDashboard";
import ActivityTimeline from "../../components/complaints/ActivityTimeline";
import { getComplaintActivities, requestComplaintReopen } from "../../services/complaints";

const statusTones = {
  Submitted: "bg-amber-50 text-amber-700",
  Pending: "bg-amber-50 text-amber-700",
  "Under Review": "bg-violet-50 text-violet-700",
  Assigned: "bg-indigo-50 text-indigo-700",
  "In Progress": "bg-blue-50 text-blue-700",
  Resolved: "bg-emerald-50 text-emerald-700",
  Closed: "bg-emerald-50 text-emerald-700",
  Rejected: "bg-rose-50 text-rose-700",
};

function ComplaintDetails() {
  const { complaintId } = useParams();
  const [complaint, setComplaint] = useState(null);
  const [loading, setLoading] = useState(true);
  const [history, setHistory] = useState([]);
  const [activities, setActivities] = useState([]);
  const [loadingActivities, setLoadingActivities] = useState(true);

  // Reopen Request state
  const [showReopenBox, setShowReopenBox] = useState(false);
  const [reopenReason, setReopenReason] = useState("");
  const [submittingReopen, setSubmittingReopen] = useState(false);

  const fetchDetails = () => {
    Promise.all([
      API.get(`/complaints/${complaintId}`),
      API.get(`/complaints/${complaintId}/history`),
      getComplaintActivities(complaintId).catch(() => [])
    ]).then(([complaintResponse, historyResponse, activityList]) => {
        setComplaint(complaintResponse.data);
        setHistory(historyResponse.data);
        setActivities(activityList);
      })
      .catch((error) => toast.error(error.response?.data?.detail || "Complaint not found."))
      .finally(() => {
        setLoading(false);
        setLoadingActivities(false);
      });
  };

  useEffect(() => {
    fetchDetails();
  }, [complaintId]);

  const handleRequestReopen = async (e) => {
    e.preventDefault();
    if (!reopenReason.trim() || reopenReason.trim().length < 5) {
      toast.error("Please explain why this complaint is not resolved (at least 5 characters).");
      return;
    }
    setSubmittingReopen(true);
    try {
      await requestComplaintReopen(complaintId, { reason: reopenReason.trim() });
      toast.success("Reopening request submitted for administrative review.");
      setShowReopenBox(false);
      setReopenReason("");
      fetchDetails();
    } catch (err) {
      toast.error(err.response?.data?.detail || "Failed to submit reopening request.");
    } finally {
      setSubmittingReopen(false);
    }
  };

  if (loading) return <p className="py-12 text-center text-sm text-slate-500">Loading complaint...</p>;
  if (!complaint) {
    return (
      <section className="mx-auto max-w-xl rounded-2xl border border-slate-200 bg-white p-8 text-center shadow-sm">
        <h1 className="text-xl font-bold text-[#102C46]">Complaint not found</h1>
        <p className="mt-2 text-sm text-slate-500">This reference doesn’t match a report in the current database.</p>
        <Link to="/citizen/complaints" className="mt-5 inline-flex text-sm font-semibold text-[#176B4D] hover:underline">
          Back to complaints
        </Link>
      </section>
    );
  }

  const isResolvedOrClosed = complaint.status === "Resolved" || complaint.status === "Closed";

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <Link to="/citizen/complaints" className="inline-flex items-center gap-2 text-sm font-medium text-slate-500 transition-colors hover:text-[#176B4D]">
        <ArrowLeft size={16} /> All complaints
      </Link>

      <article className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
        <header className="border-b border-slate-100 bg-slate-50/70 p-6 sm:p-8">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <span className="text-xs font-semibold tracking-wide text-[#176B4D]">{complaint.complaint_id}</span>
            <span className={`rounded-full px-3 py-1.5 text-xs font-semibold ${statusTones[complaint.status] || "bg-slate-100 text-slate-600"}`}>
              {complaint.status}
            </span>
          </div>
          <h1 className="mt-4 text-2xl font-bold leading-tight text-[#102C46]">{complaint.title}</h1>
          <p className="mt-2 text-sm text-slate-500">Your report details and latest status.</p>
        </header>

        <div className="space-y-6 p-6 sm:p-8">
          {/* Day 15 Reopening Request / Status Banner */}
          {complaint.reopen_requested ? (
            <div className="rounded-xl border border-indigo-200 bg-indigo-50/70 p-4 space-y-2 text-xs">
              <div className="flex items-center gap-2 font-bold text-indigo-900">
                <RotateCcw size={15} /> Reopening Request Under Review
              </div>
              <p className="text-indigo-800 leading-relaxed">
                You requested this complaint to be reopened with the reason:
              </p>
              <div className="rounded-lg bg-white p-2.5 border border-indigo-100 font-medium text-slate-700 italic">
                "{complaint.reopen_reason}"
              </div>
              <p className="text-[11px] text-indigo-600">
                Our municipal administration is reviewing your request. You will be notified once re-evaluated.
              </p>
            </div>
          ) : isResolvedOrClosed && !showReopenBox ? (
            <div className="flex items-center justify-between rounded-xl border border-slate-200 bg-slate-50 p-4">
              <div>
                <p className="text-xs font-bold text-[#102C46]">Is the issue still unresolved or recurring?</p>
                <p className="text-[11px] text-slate-500">You can request municipal officers to reopen and re-inspect this complaint.</p>
              </div>
              <button
                type="button"
                onClick={() => setShowReopenBox(true)}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-bold text-slate-700 hover:bg-slate-100 shadow-2xs"
              >
                <RotateCcw size={13} /> Request Reopen
              </button>
            </div>
          ) : isResolvedOrClosed && showReopenBox ? (
            <form onSubmit={handleRequestReopen} className="rounded-xl border border-amber-200 bg-amber-50/60 p-4 space-y-3">
              <div className="flex items-center justify-between">
                <p className="text-xs font-bold text-amber-950">Reason for Requesting Reopening</p>
                <button
                  type="button"
                  onClick={() => setShowReopenBox(false)}
                  className="text-xs text-slate-400 hover:text-slate-600 font-medium"
                >
                  Cancel
                </button>
              </div>
              <textarea
                value={reopenReason}
                onChange={(e) => setReopenReason(e.target.value)}
                placeholder="Explain why the problem is still unresolved, recurred, or needs further work..."
                rows={3}
                className="w-full text-xs rounded-lg border border-amber-200 bg-white p-2.5 outline-none focus:border-[#176B4D]"
              />
              <div className="flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setShowReopenBox(false)}
                  className="rounded-lg border px-3 py-1 text-xs font-semibold text-slate-600 hover:bg-white"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submittingReopen}
                  className="rounded-lg bg-[#176B4D] px-3.5 py-1 text-xs font-bold text-white hover:bg-[#13543d] disabled:opacity-50"
                >
                  {submittingReopen ? "Submitting..." : "Submit Reopening Request"}
                </button>
              </div>
            </form>
          ) : null}

          <div className="grid gap-4 sm:grid-cols-2">
            <div className="flex items-start gap-3 rounded-xl border border-slate-100 p-4">
              <Tag size={17} className="mt-0.5 text-[#176B4D]" />
              <div>
                <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-400">Category</p>
                <p className="mt-1 text-sm font-medium text-[#172B3A]">{complaint.category}</p>
              </div>
            </div>
            <div className="flex items-start gap-3 rounded-xl border border-slate-100 p-4">
              <CalendarDays size={17} className="mt-0.5 text-[#176B4D]" />
              <div>
                <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-400">Submitted</p>
                <p className="mt-1 text-sm font-medium text-[#172B3A]">{formatComplaintDate(complaint.created_at)}</p>
              </div>
            </div>
            <div className="flex items-start gap-3 rounded-xl border border-slate-100 p-4">
              <Tag size={17} className="mt-0.5 text-[#176B4D]" />
              <div>
                <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-400">Department</p>
                <p className="mt-1 text-sm font-medium text-[#172B3A]">{complaint.department_name || "General Municipal Services"}</p>
              </div>
            </div>
            <div className="flex items-start gap-3 rounded-xl border border-slate-100 p-4">
              <Tag size={17} className="mt-0.5 text-[#176B4D]" />
              <div>
                <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-400">Priority</p>
                <p className="mt-1 text-sm font-medium text-[#172B3A]">{complaint.priority || "Normal"}</p>
              </div>
            </div>
            <div className="flex items-start gap-3 rounded-xl border border-slate-100 p-4 sm:col-span-2">
              <MapPin size={17} className="mt-0.5 text-[#176B4D]" />
              <div>
                <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-400">Location</p>
                <p className="mt-1 text-sm font-medium text-[#172B3A]">{complaint.location}</p>
              </div>
            </div>
          </div>

          <section>
            <h2 className="text-sm font-semibold text-[#172B3A]">Description</h2>
            <p className="mt-2 whitespace-pre-wrap text-sm leading-6 text-slate-600">
              {complaint.description || "No additional description was provided."}
            </p>
          </section>
          
          <section className="rounded-xl border border-slate-200 bg-slate-50/50 p-5">
            <h2 className="text-sm font-bold text-[#102C46] mb-4">Complaint Activity Timeline</h2>
            <ActivityTimeline activities={activities} loading={loadingActivities} />
          </section>
        </div>
      </article>
      <p className="text-center text-xs text-slate-400">Status information is updated by the CivicFix review team.</p>
    </div>
  );
}

export default ComplaintDetails;
