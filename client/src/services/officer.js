import API from "./api";

export const getOfficerStats = async () => (await API.get("/officer/dashboard/stats")).data;
export const getOfficerComplaints = async (params) => (await API.get("/officer/complaints", { params })).data;
export const getOfficerComplaint = async (complaintId) => (await API.get(`/officer/complaints/${complaintId}`)).data;
export const updateOfficerComplaintStatus = async (complaintId, payload) => (await API.patch(`/officer/complaints/${complaintId}/status`, payload)).data;
export const getOfficerComplaintHistory = async (complaintId) => (await API.get(`/officer/complaints/${complaintId}/history`)).data;
