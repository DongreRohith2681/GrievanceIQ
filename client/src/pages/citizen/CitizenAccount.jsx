import { useState } from "react";
import { useLocation } from "react-router-dom";
import toast from "react-hot-toast";
import { BellRing, Check, ShieldCheck, UserRound } from "lucide-react";
import { useAuth } from "../../context/AuthContext";

const PREFERENCES_KEY = "civicfix.citizen.preferences";

function readPreferences() {
  try {
    return JSON.parse(window.localStorage.getItem(PREFERENCES_KEY)) || { emailUpdates: true, statusUpdates: true, productNews: false };
  } catch {
    return { emailUpdates: true, statusUpdates: true, productNews: false };
  }
}

function CitizenAccount() {
  const isSettings = useLocation().pathname.endsWith("/settings");
  const { user, loading } = useAuth();
  const [preferences, setPreferences] = useState(readPreferences);

  if (loading) return <p className="py-12 text-center text-sm text-slate-500">Loading profile...</p>;
  if (!user) return <p className="py-12 text-center text-sm text-rose-600">Unable to load your profile.</p>;

  const togglePreference = (name) => {
    const updated = { ...preferences, [name]: !preferences[name] };
    setPreferences(updated);
    window.localStorage.setItem(PREFERENCES_KEY, JSON.stringify(updated));
    toast.success("Preferences updated");
  };

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <header><p className="text-xs font-semibold uppercase tracking-[0.15em] text-[#176B4D]">Account</p><h1 className="mt-2 text-2xl font-bold tracking-tight text-[#102C46]">{isSettings ? "Settings" : "My profile"}</h1><p className="mt-1 text-sm text-slate-500">Manage your citizen portal details and preferences.</p></header>
      {isSettings ? <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-7"><div className="flex items-center gap-3 border-b border-slate-100 pb-5"><span className="grid size-10 place-items-center rounded-xl bg-[#176B4D]/10 text-[#176B4D]"><BellRing size={19} /></span><div><h2 className="text-sm font-bold text-[#172B3A]">Notification preferences</h2><p className="mt-1 text-xs text-slate-500">Choose which updates you want to receive.</p></div></div><div className="divide-y divide-slate-100">{[["emailUpdates", "Email notifications", "Receive important account and city service emails."], ["statusUpdates", "Complaint status updates", "Get notified when a report is reviewed or updated."], ["productNews", "CivicFix news", "Occasional platform announcements and community news."]].map(([name, label, description]) => <label key={name} className="flex cursor-pointer items-start justify-between gap-4 py-4"><span><span className="block text-sm font-semibold text-[#172B3A]">{label}</span><span className="mt-1 block text-xs leading-5 text-slate-500">{description}</span></span><input type="checkbox" checked={preferences[name]} onChange={() => togglePreference(name)} className="mt-1 size-4 shrink-0 accent-[#176B4D]" aria-label={label} /></label>)}</div></section> : <section className="space-y-5 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-7"><div className="flex items-center gap-3 border-b border-slate-100 pb-5"><span className="grid size-10 place-items-center rounded-xl bg-[#176B4D]/10 text-[#176B4D]"><UserRound size={19} /></span><div><h2 className="text-sm font-bold text-[#172B3A]">Personal information</h2><p className="mt-1 text-xs text-slate-500">Details from your authenticated CivicFix account.</p></div></div><div><p className="text-xs font-semibold uppercase tracking-wide text-slate-400">Full name</p><p className="mt-1 text-sm font-medium text-[#172B3A]">{user.full_name}</p></div><div><p className="text-xs font-semibold uppercase tracking-wide text-slate-400">Email address</p><p className="mt-1 text-sm font-medium text-[#172B3A]">{user.email}</p></div><div><p className="text-xs font-semibold uppercase tracking-wide text-slate-400">Role</p><p className="mt-1 capitalize text-sm font-medium text-[#172B3A]">{user.role}</p></div><div><p className="text-xs font-semibold uppercase tracking-wide text-slate-400">Account status</p><p className="mt-1 flex items-center gap-1.5 text-sm font-medium text-emerald-700"><ShieldCheck size={16} /> {user.is_active ? "Active" : "Inactive"}</p></div></section>}
      <p className="flex items-center justify-center gap-1.5 text-xs text-slate-400"><Check size={13} /> Profile details are loaded from your authenticated account.</p>
    </div>
  );
}

export default CitizenAccount;
