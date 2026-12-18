import React from "react";
import {
  FileText,
  Clock3,
  LoaderCircle,
  CheckCircle2,
  AlertCircle,
  Building2,
  UserCheck,
  Tag,
  CircleDot
} from "lucide-react";

const activityIcons = {
  COMPLAINT_SUBMITTED: FileText,
  CATEGORY_CHANGED: Tag,
  DEPARTMENT_ASSIGNED: Building2,
  DEPARTMENT_CHANGED: Building2,
  PRIORITY_CHANGED: AlertCircle,
  OFFICER_ASSIGNED: UserCheck,
  STATUS_CHANGED: CircleDot,
  COMPLAINT_RESOLVED: CheckCircle2,
  COMPLAINT_CLOSED: CheckCircle2,
};

const activityColors = {
  COMPLAINT_SUBMITTED: "bg-blue-50 text-blue-700 border-blue-200",
  CATEGORY_CHANGED: "bg-purple-50 text-purple-700 border-purple-200",
  DEPARTMENT_ASSIGNED: "bg-amber-50 text-amber-700 border-amber-200",
  DEPARTMENT_CHANGED: "bg-amber-50 text-amber-700 border-amber-200",
  PRIORITY_CHANGED: "bg-rose-50 text-rose-700 border-rose-200",
  OFFICER_ASSIGNED: "bg-indigo-50 text-indigo-700 border-indigo-200",
  STATUS_CHANGED: "bg-slate-50 text-slate-700 border-slate-200",
  COMPLAINT_RESOLVED: "bg-emerald-50 text-emerald-700 border-emerald-200",
  COMPLAINT_CLOSED: "bg-emerald-50 text-emerald-700 border-emerald-200",
};

export default function ActivityTimeline({ activities = [], loading = false }) {
  if (loading) {
    return (
      <div className="py-6 flex items-center justify-center text-slate-400 gap-2 text-sm">
        <LoaderCircle size={18} className="animate-spin" />
        Loading activity timeline...
      </div>
    );
  }

  if (!activities || activities.length === 0) {
    return (
      <div className="p-6 text-center rounded-xl border border-dashed border-slate-200 text-xs text-slate-400">
        No activity logged for this complaint yet.
      </div>
    );
  }

  return (
    <div className="relative pl-6 space-y-6 before:absolute before:bottom-2 before:top-2 before:left-[11px] before:w-[2px] before:bg-slate-200">
      {activities.map((act, index) => {
        const Icon = activityIcons[act.activity_type] || CircleDot;
        const colorClass = activityColors[act.activity_type] || "bg-slate-50 text-slate-700 border-slate-200";

        return (
          <div key={act.id || index} className="relative flex items-start gap-3">
            <div
              className={`relative z-10 flex h-6 w-6 -ml-[23px] items-center justify-center rounded-full border bg-white shadow-xs ${colorClass}`}
            >
              <Icon size={13} />
            </div>
            <div className="flex-1 rounded-xl border border-slate-100 bg-white p-3.5 shadow-xs">
              <div className="flex flex-wrap items-center justify-between gap-1">
                <span className="text-xs font-bold text-[#102C46]">
                  {act.activity_type.replace(/_/g, " ")}
                </span>
                <span className="text-[11px] font-medium text-slate-400">
                  {new Date(act.created_at).toLocaleString([], {
                    dateStyle: "medium",
                    timeStyle: "short",
                  })}
                </span>
              </div>
              <p className="mt-1 text-xs text-slate-600 leading-relaxed">
                {act.description}
              </p>
              <div className="mt-2 flex items-center gap-1.5 text-[11px] text-slate-400">
                <span className="font-semibold text-slate-500">{act.performed_by_name}</span>
                <span>•</span>
                <span className="rounded-sm bg-slate-100 px-1.5 py-0.2 text-[10px] uppercase font-bold text-slate-500">
                  {act.performed_by_role}
                </span>
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
