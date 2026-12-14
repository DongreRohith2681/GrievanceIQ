import API from "./api";

export const getOfficerStats = async () => (await API.get("/officer/dashboard/stats")).data;
export const getOfficerComplaints = async (params) => (await API.get("/officer/complaints", { params })).data;
export const getOfficerComplaint = async (complaintId) => (await API.get(`/officer/complaints/${complaintId}`)).data;
