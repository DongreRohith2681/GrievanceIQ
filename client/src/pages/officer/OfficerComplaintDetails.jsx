import { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ArrowLeft, ImageOff } from "lucide-react";
import toast from "react-hot-toast";
import ActivityTimeline from "../../components/complaints/ActivityTimeline";
import { getComplaintActivities } from "../../services/complaints";
import {
  getOfficerComplaint,
  getOfficerComplaintHistory,
  updateOfficerComplaintStatus
} from "../../services/officer";

function OfficerComplaintDetails() {
  const { complaintId } = useParams();
  const [complaint, setComplaint] = useState(null);
  const [history, setHistory] = useState([]);
  const [activities, setActivities] = useState([]);
  const [loadingActivities, setLoadingActivities] = useState(true);
  const [status, setStatus] = useState("");
  const [remarks, setRemarks] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  const load = useCallback(async () => {
    setLoadingActivities(true);
    try {
      const [item, events, activityList] = await Promise.all([
        getOfficerComplaint(complaintId),
        getOfficerComplaintHistory(complaintId),
        getComplaintActivities(complaintId).catch(() => [])
      ]);
      setComplaint(item);
      setStatus(item.status === "Submitted" ? "Pending" : item.status);
      setHistory(events || []);
      setActivities(activityList || []);
    } catch (error) {
      toast.error(error.response?.data?.detail || "Unable to load complaint.");
    } finally {
      setLoading(false);
      setLoadingActivities(false);
    }
  }, [complaintId]);

  useEffect(() => {
    load();
  }, [load]);

  const save = async () => {
    setSaving(true);
    try {
      await updateOfficerComplaintStatus(complaintId, {
        status,
        remarks: remarks || null
      });
      await load();
      setRemarks("");
      toast.success("Progress update saved");
    } catch (error) {
      toast.error(error.response?.data?.detail || "Unable to update status.");
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <p className="py-12 text-center text-sm text-slate-500">Loading complaint...</p>;
  if (!complaint) return null;

  return (
    <div className="mx-auto max-w-3xl space-y-5">
      <Link
        to="/officer/dashboard"
        className="inline-flex items-center gap-2 text-sm font-semibold text-[#176B4D]"
      >
        <ArrowLeft size={16} /> Back to assigned complaints
      </Link>
      
      <article className="space-y-6 rounded-2xl border bg-white p-6 shadow-sm">
        <header>
          <p className="text-xs font-semibold text-[#176B4D]">{complaint.complaint_id}</p>
          <h1 className="mt-2 text-2xl font-bold text-[#102C46]">{complaint.title}</h1>
          <p className="mt-2 text-sm text-slate-500">
            {complaint.category} · Priority: <span className="font-semibold text-[#172B3A]">{complaint.priority || "Normal"}</span> · {complaint.status}
          </p>
        </header>

        <section className="rounded-xl border bg-slate-50 p-4">
          <h2 className="text-sm font-bold text-[#102C46]">Update progress</h2>
          <div className="mt-3 grid gap-3 sm:grid-cols-[1fr_2fr_auto]">
            <select
              value={status}
              onChange={(event) => setStatus(event.target.value)}
              className="h-10 rounded-lg border bg-white px-3 text-sm outline-none"
            >
              <option>Pending</option>
              <option>In Progress</option>
              <option>Resolved</option>
            </select>
            <input
              value={remarks}
              onChange={(event) => setRemarks(event.target.value)}
              placeholder="Progress remarks"
              className="h-10 rounded-lg border px-3 text-sm outline-none"
            />
            <button
              disabled={saving}
              onClick={save}
              className="rounded-lg bg-[#176B4D] px-4 text-sm font-semibold text-white transition hover:bg-[#13543d] disabled:opacity-50"
            >
              {saving ? "Saving..." : "Submit update"}
            </button>
          </div>
        </section>

        <div>
          <p className="text-xs uppercase text-slate-400 font-semibold">Location</p>
          <p className="mt-1 text-sm text-[#172B3A]">{complaint.location}</p>
        </div>

        <section>
          <h2 className="text-sm font-bold text-[#102C46]">Description</h2>
          <p className="mt-2 whitespace-pre-wrap text-sm leading-6 text-slate-600">
            {complaint.description}
          </p>
        </section>

        {complaint.image_url ? (
          <img
            src={complaint.image_url}
            alt="Complaint evidence"
            className="max-h-80 rounded-xl object-contain"
          />
        ) : (
          <div className="flex items-center gap-2 text-sm text-slate-400">
            <ImageOff size={18} /> No supporting image available
          </div>
        )}

        <section className="rounded-xl border bg-slate-50/50 p-5">
          <h2 className="text-sm font-bold text-[#102C46] mb-4">Complaint Activity Timeline</h2>
          <ActivityTimeline activities={activities} loading={loadingActivities} />
        </section>
      </article>
    </div>
  );
}

export default OfficerComplaintDetails;
