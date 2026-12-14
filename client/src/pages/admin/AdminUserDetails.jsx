import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ArrowLeft } from "lucide-react";
import toast from "react-hot-toast";
import { getAdminUser } from "../../services/admin";

function AdminUserDetails() {
  const { userId } = useParams();
  const [user, setUser] = useState(null);
  useEffect(() => { getAdminUser(userId).then(setUser).catch((error) => toast.error(error.response?.data?.detail || "Unable to load user.")); }, [userId]);
  if (!user) return <p className="py-12 text-center text-sm text-slate-500">Loading user...</p>;
  return <div className="space-y-6"><Link to="/admin/users" className="inline-flex items-center gap-2 text-sm font-semibold text-[#176B4D]"><ArrowLeft size={16} /> Back to users</Link><section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"><p className="text-xs uppercase tracking-wider text-[#176B4D]">User #{user.id}</p><h1 className="mt-2 text-2xl font-bold text-[#102C46]">{user.full_name}</h1><p className="mt-1 text-sm text-slate-500">{user.email} · <span className="capitalize">{user.role}</span></p><div className="mt-6 grid gap-4 sm:grid-cols-3"><div><p className="text-xs text-slate-400">Registered</p><p className="mt-1 text-sm">{new Date(user.created_at).toLocaleDateString()}</p></div><div><p className="text-xs text-slate-400">Total complaints</p><p className="mt-1 text-xl font-bold">{user.total_complaints}</p></div><div><p className="text-xs text-slate-400">Resolved / pending</p><p className="mt-1 text-xl font-bold">{user.resolved_complaints} / {user.pending_complaints}</p></div></div></section><section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"><h2 className="font-bold text-[#102C46]">Complaint history</h2>{user.complaints.length ? <div className="mt-4 divide-y">{user.complaints.map((item) => <div key={item.complaint_id} className="flex items-center justify-between gap-3 py-3 text-sm"><span><b>{item.complaint_id}</b> · {item.title}</span><span className="text-slate-500">{item.status}</span></div>)}</div> : <p className="mt-4 text-sm text-slate-500">No complaints found.</p>}</section></div>;
}
export default AdminUserDetails;
