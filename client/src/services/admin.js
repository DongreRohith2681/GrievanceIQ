import API from "./api";

const adminPath = "/admin/dashboard";
const complaintsPath = "/admin/complaints";
const usersPath = "/admin/users";
export const getAdminDashboardStats = async () => (await API.get(`${adminPath}/stats`)).data;
export const getRecentComplaints = async () => (await API.get(`${adminPath}/recent-complaints`)).data;
export const getStatusDistribution = async () => (await API.get(`${adminPath}/status-distribution`)).data;
export const getCategoryDistribution = async () => (await API.get(`${adminPath}/category-distribution`)).data;
export const getMonthlyTrends = async () => (await API.get(`${adminPath}/monthly-trends`)).data;
export const getAdminComplaints = async (params) => (await API.get(complaintsPath, { params })).data;
export const getAdminComplaint = async (complaintId) => (await API.get(`${complaintsPath}/${complaintId}`)).data;
export const updateAdminComplaintStatus = async (complaintId, payload) => (await API.patch(`${complaintsPath}/${complaintId}/status`, payload)).data;
export const getAdminComplaintHistory = async (complaintId) => (await API.get(`${complaintsPath}/${complaintId}/history`)).data;
export const getAdminUsers = async (params) => (await API.get(usersPath, { params })).data;
export const getAdminUser = async (userId) => (await API.get(`${usersPath}/${userId}`)).data;
export const updateAdminUserRole = async (userId, role) => (await API.patch(`${usersPath}/${userId}/role`, { role })).data;
