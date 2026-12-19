import { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  ArrowLeft,
  ImageOff,
  Building2,
  Clock,
  Flame,
  RotateCcw,
  CheckCircle2,
  XCircle,
  AlertTriangle
} from "lucide-react";
import toast from "react-hot-toast";
import ActivityTimeline from "../../components/complaints/ActivityTimeline";
import { getComplaintActivities } from "../../services/complaints";
import {
  assignAdminComplaint,
  getAdminComplaint,
  getAdminComplaintHistory,
  getAdminOfficers,
  updateAdminComplaintStatus,
  updateAdminComplaintDepartment,
  updateAdminComplaintPriority,
  escalateAdminComplaint,
  approveAdminReopen
} from "../../services/admin";

const statuses = ["Submitted", "Under Review", "Assigned", "In Progress", "Resolved", "Closed", "Rejected"];
const priorities = ["Low", "Normal", "Medium", "High", "Critical"];
const departments = [
  "Roads & Infrastructure Department",
  "Water Supply & Sewage Board",
  "Sanitation & Waste Management",
  "Electrical & Streetlighting Department",
  "Public Safety & Municipal Enforcement",
  "General Municipal Services"
];

function AdminComplaintDetails() {
  const { complaintId } = useParams();
  const [complaint, setComplaint] = useState(null);
  const [history, setHistory] = useState([]);
  const [activities, setActivities] = useState([]);
  const [loadingActivities, setLoadingActivities] = useState(true);
  const [officers, setOfficers] = useState([]);
  const [officerId, setOfficerId] = useState("");
  const [status, setStatus] = useState("");
  const [priority, setPriority] = useState("");
  const [departmentName, setDepartmentName] = useState("");
  const [remarks, setRemarks] = useState("");
  const [saving, setSaving] = useState(false);
  const [isEditingDept, setIsEditingDept] = useState(false);

  // Day 15 Escalation & Reopening review states
  const [escalating, setEscalating] = useState(false);
  const [escalationReason, setEscalationReason] = useState("");
  const [showEscalateModal, setShowEscalateModal] = useState(false);
  const [reopenActionRemarks, setReopenActionRemarks] = useState("");
  const [processingReopen, setProcessingReopen] = useState(false);

  const load = useCallback(async () => {
    try {
      setLoadingActivities(true);
      const [item, events, officerData, activityList] = await Promise.all([
        getAdminComplaint(complaintId),
        getAdminComplaintHistory(complaintId),
        getAdminOfficers(),
        getComplaintActivities(complaintId).catch(() => [])
      ]);
      setComplaint(item);
      setStatus(item.status);
      setPriority(item.priority || "Normal");
      setDepartmentName(item.department_name || "General Municipal Services");
      setHistory(events || []);
      setActivities(activityList || []);
      setOfficers(officerData.items || []);
      setOfficerId(item.department_id ? String(item.department_id) : "");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Unable to load complaint details.");
    } finally {
      setLoadingActivities(false);
    }
  }, [complaintId]);

  useEffect(() => {
    load();
  }, [load]);

  const save = async () => {
    setSaving(true);
    try {
      if (departmentName !== complaint.department_name) {
        await updateAdminComplaintDepartment(complaintId, {
          department_name: departmentName,
          remarks: remarks || null
        });
      }
      if (priority !== (complaint.priority || "Normal")) {
        await updateAdminComplaintPriority(complaintId, { priority, remarks: remarks || null });
      }
      if (status !== complaint.status || remarks) {
        await updateAdminComplaintStatus(complaintId, {
          status,
          remarks: remarks || null
        });
      }
      if (officerId !== (complaint.department_id ? String(complaint.department_id) : "")) {
        await assignAdminComplaint(complaintId, officerId);
      }
      await load();
      setRemarks("");
      setIsEditingDept(false);
      toast.success("Complaint updated successfully");
    } catch (error) {
      toast.error(error.response?.data?.detail || "Unable to update complaint.");
    } finally {
      setSaving(false);
    }
  };

  const handleEscalate = async () => {
    setEscalating(true);
    try {
      await escalateAdminComplaint(complaintId, { reason: escalationReason || "Breached standard municipal resolution SLA." });
      await load();
      setShowEscalateModal(false);
      setEscalationReason("");
      toast.success("Complaint escalated to municipal leadership");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Unable to escalate complaint.");
    } finally {
      setEscalating(false);
    }
  };

  const handleReopenDecision = async (approved) => {
    setProcessingReopen(true);
    try {
      await approveAdminReopen(complaintId, {
        approved,
        remarks: reopenActionRemarks || (approved ? "Reopening approved for field re-inspection." : "Reopening request declined.")
      });
      await load();
      setReopenActionRemarks("");
      toast.success(approved ? "Complaint reopened to In Progress" : "Reopening request declined");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Unable to process reopening request.");
    } finally {
      setProcessingReopen(false);
    }
  };

  if (!complaint) return <p className="py-12 text-center text-sm text-slate-500">Loading complaint details...</p>;

  return (
    <div className="mx-auto max-w-3xl space-y-5">
      <Link to="/admin/complaints" className="inline-flex items-center gap-2 text-sm font-semibold text-[#176B4D]">
        <ArrowLeft size={16} /> All complaints
      </Link>
      
      <article className="space-y-6 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <header>
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="text-xs font-semibold text-[#176B4D]">{complaint.complaint_id}</span>
            <div className="flex flex-wrap items-center gap-2">
              {complaint.is_overdue && (
                <span className="inline-flex items-center gap-1 rounded-full bg-rose-50 border border-rose-200 px-2.5 py-0.5 text-xs font-bold text-rose-700">
                  <Clock size={12} /> Overdue SLA
                </span>
              )}
              {complaint.is_escalated && (
                <span className="inline-flex items-center gap-1 rounded-full bg-amber-50 border border-amber-200 px-2.5 py-0.5 text-xs font-bold text-amber-800">
                  <Flame size={12} /> Escalated
                </span>
              )}
              {complaint.reopen_requested && (
                <span className="inline-flex items-center gap-1 rounded-full bg-indigo-50 border border-indigo-200 px-2.5 py-0.5 text-xs font-bold text-indigo-700">
                  <RotateCcw size={12} /> Reopen Requested
                </span>
              )}
            </div>
          </div>

          <h1 className="mt-2 text-2xl font-bold text-[#102C46]">{complaint.title}</h1>
          <p className="mt-2 text-sm text-slate-500">
            {complaint.category} · Priority: <span className="font-semibold text-[#172B3A]">{complaint.priority || "Normal"}</span> · Status: <span className="font-semibold text-[#172B3A]">{complaint.status}</span>
          </p>
        </header>

        {/* Day 15 Reopen Request Review Card */}
        {complaint.reopen_requested && (
          <div className="rounded-xl border border-indigo-200 bg-indigo-50/60 p-4 space-y-3">
            <div className="flex items-center gap-2 text-indigo-900 font-bold text-sm">
              <RotateCcw size={16} /> Citizen Reopening Request Pending
            </div>
            <p className="text-xs text-indigo-800 bg-white/80 p-3 rounded-lg border border-indigo-100 leading-relaxed">
              <span className="font-semibold block text-indigo-950 mb-1">Citizen's Explanation:</span>
              {complaint.reopen_reason || "Citizen indicated the issue remains unresolved."}
            </p>
            <div className="space-y-2 pt-1">
              <input
                type="text"
                value={reopenActionRemarks}
                onChange={(e) => setReopenActionRemarks(e.target.value)}
                placeholder="Admin remarks on approval/rejection (optional)..."
                className="w-full text-xs h-9 rounded-lg border border-indigo-200 bg-white px-3 outline-none"
              />
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  disabled={processingReopen}
                  onClick={() => handleReopenDecision(true)}
                  className="flex items-center gap-1 bg-[#176B4D] text-white px-3 py-1.5 rounded-lg text-xs font-bold hover:bg-[#13543d] disabled:opacity-50"
                >
                  <CheckCircle2 size={13} /> Approve Reopening (Return to In Progress)
                </button>
                <button
                  type="button"
                  disabled={processingReopen}
                  onClick={() => handleReopenDecision(false)}
                  className="flex items-center gap-1 border border-rose-300 text-rose-700 bg-white px-3 py-1.5 rounded-lg text-xs font-bold hover:bg-rose-50 disabled:opacity-50"
                >
                  <XCircle size={13} /> Decline Reopening
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Escalation Control Tray */}
        <div className="flex items-center justify-between p-3.5 rounded-xl border border-slate-200 bg-slate-50 text-xs">
          <div>
            <span className="font-bold text-slate-700">Complaint Escalation: </span>
            {complaint.is_escalated ? (
              <span className="text-amber-800 font-semibold">
                Escalated ({complaint.escalation_reason || "SLA breach"})
              </span>
            ) : (
              <span className="text-slate-500">Standard priority monitoring</span>
            )}
          </div>
          {!complaint.is_escalated && (
            <button
              type="button"
              onClick={() => setShowEscalateModal(true)}
              className="inline-flex items-center gap-1 font-semibold text-amber-700 bg-amber-50 border border-amber-200 px-2.5 py-1 rounded-lg hover:bg-amber-100"
            >
              <Flame size={13} /> Escalate to Administration
            </button>
          )}
        </div>

        {/* Modal for Escalation */}
        {showEscalateModal && (
          <div className="rounded-xl border border-amber-300 bg-amber-50/70 p-4 space-y-2.5 text-xs">
            <p className="font-bold text-amber-900">Escalate Complaint to Leadership</p>
            <p className="text-amber-800 text-[11px]">
              Provide a rationale for urgent escalation (e.g., SLA breach, public safety hazard, repeated delay).
            </p>
            <input
              type="text"
              value={escalationReason}
              onChange={(e) => setEscationReason(e.target.value)}
              placeholder="Escalation rationale..."
              className="w-full h-9 rounded-lg border border-amber-200 bg-white px-3 text-xs outline-none"
            />
            <div className="flex gap-2">
              <button
                type="button"
                disabled={escalating}
                onClick={handleEscalate}
                className="bg-amber-800 text-white font-bold px-3 py-1.5 rounded-lg text-xs hover:bg-amber-900 disabled:opacity-50"
              >
                {escalating ? "Escalating..." : "Confirm Escalation"}
              </button>
              <button
                type="button"
                onClick={() => setShowEscalateModal(false)}
                className="border border-slate-200 bg-white text-slate-700 px-3 py-1.5 rounded-lg text-xs font-semibold hover:bg-slate-50"
              >
                Cancel
              </button>
            </div>
          </div>
        )}

        {/* Department Info & Reassignment Section */}
        <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs uppercase font-semibold text-slate-500">Assigned Department</p>
              <p className="mt-0.5 text-sm font-bold text-[#102C46]">
                {complaint.department_name || "General Municipal Services"}
              </p>
            </div>
            {!isEditingDept && (
              <button
                type="button"
                onClick={() => setIsEditingDept(true)}
                className="text-xs font-semibold text-[#176B4D] hover:underline"
              >
                Reassign Department
              </button>
            )}
          </div>

          {isEditingDept && (
            <div className="mt-3 space-y-2 border-t border-slate-200 pt-3">
              <label className="block text-xs font-semibold text-slate-600">Select New Department</label>
              <select
                value={departmentName}
                onChange={(e) => setDepartmentName(e.target.value)}
                className="h-10 w-full rounded-lg border bg-white px-3 text-sm text-[#172B3A] outline-none"
              >
                {departments.map((dept) => (
                  <option key={dept} value={dept}>{dept}</option>
                ))}
              </select>
              <p className="text-[11px] text-amber-700">
                Note: Changing department will safely clear the current officer assignment for reassignment review.
              </p>
              <div className="flex gap-2 pt-1">
                <button
                  type="button"
                  disabled={saving || departmentName === (complaint.department_name || "General Municipal Services")}
                  onClick={async () => {
                    setSaving(true);
                    try {
                      await updateAdminComplaintDepartment(complaintId, {
                        department_name: departmentName,
                        remarks: remarks || "Department reassigned by administrator."
                      });
                      await load();
                      setIsEditingDept(false);
                      toast.success(`Department updated to ${departmentName}`);
                    } catch (err) {
                      toast.error(err.response?.data?.detail || "Failed to update department");
                    } finally {
                      setSaving(false);
                    }
                  }}
                  className="rounded-lg bg-[#176B4D] px-3.5 py-1.5 text-xs font-semibold text-white hover:bg-[#13543d] disabled:opacity-50"
                >
                  {saving ? "Saving..." : "Save Department"}
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setDepartmentName(complaint.department_name || "General Municipal Services");
                    setIsEditingDept(false);
                  }}
                  className="rounded-lg border px-3 py-1.5 text-xs font-semibold text-slate-600 hover:bg-slate-100"
                >
                  Cancel
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Officer Assignment & Status Section */}
        <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
          <h2 className="text-sm font-bold text-[#102C46]">Assign Officer and Update Status</h2>
          
          <div className="mt-3">
            <label className="block text-xs font-semibold text-slate-600 mb-1">Assign to Officer</label>
            <select
              value={officerId}
              onChange={(event) => setOfficerId(event.target.value)}
              className="h-10 w-full rounded-lg border bg-white px-3 text-sm text-[#172B3A] outline-none"
            >
              <option value="">Unassigned</option>
              {officers.map((officer) => (
                <option key={officer.id} value={officer.id}>
                  {officer.full_name} ({officer.email})
                </option>
              ))}
            </select>
          </div>

          <div className="mt-3 grid gap-3 sm:grid-cols-[1fr_1fr_2fr_auto]">
            <select
              value={priority}
              onChange={(event) => setPriority(event.target.value)}
              className="h-10 rounded-lg border bg-white px-3 text-sm text-[#172B3A] outline-none"
            >
              {priorities.map((item) => (
                <option key={item}>{item}</option>
              ))}
            </select>

            <select
              value={status}
              onChange={(event) => setStatus(event.target.value)}
              className="h-10 rounded-lg border bg-white px-3 text-sm text-[#172B3A] outline-none"
            >
              {statuses.map((item) => (
                <option key={item}>{item}</option>
              ))}
            </select>
            
            <input
              value={remarks}
              onChange={(event) => setRemarks(event.target.value)}
              placeholder="Remarks or reason for update / reassignment"
              className="h-10 rounded-lg border px-3 text-sm outline-none"
            />
            
            <button
              type="button"
              disabled={
                saving ||
                (status === complaint.status &&
                  priority === (complaint.priority || "Normal") &&
                  officerId === (complaint.department_id ? String(complaint.department_id) : "") &&
                  departmentName === complaint.department_name &&
                  !remarks)
              }
              onClick={save}
              className="rounded-lg bg-[#176B4D] px-4 text-sm font-semibold text-white transition hover:bg-[#13543d] disabled:opacity-50"
            >
              {saving ? "Saving..." : "Save"}
            </button>
          </div>
        </div>

        {/* Complaint Details */}
        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <p className="text-xs uppercase text-slate-400 font-semibold">Citizen</p>
            <p className="mt-1 text-sm font-semibold text-[#172B3A]">{complaint.citizen?.full_name}</p>
            <p className="text-sm text-slate-500">{complaint.citizen?.email}</p>
          </div>
          <div>
            <p className="text-xs uppercase text-slate-400 font-semibold">Location</p>
            <p className="mt-1 text-sm font-semibold text-[#172B3A]">{complaint.location}</p>
          </div>
        </div>

        <div>
          <p className="text-xs uppercase text-slate-400 font-semibold">Description</p>
          <p className="mt-1 text-sm leading-relaxed text-slate-700 whitespace-pre-wrap">{complaint.description}</p>
        </div>

        {/* Activity Timeline */}
        <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-5">
          <h2 className="text-sm font-bold text-[#102C46] mb-4">Complaint Activity Timeline</h2>
          <ActivityTimeline activities={activities} loading={loadingActivities} />
        </div>
      </article>
    </div>
  );
}

export default AdminComplaintDetails;
