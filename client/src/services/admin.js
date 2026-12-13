import API from "./api";

const adminPath = "/admin/dashboard";
export const getAdminDashboardStats = async () => (await API.get(`${adminPath}/stats`)).data;
export const getRecentComplaints = async () => (await API.get(`${adminPath}/recent-complaints`)).data;
export const getStatusDistribution = async () => (await API.get(`${adminPath}/status-distribution`)).data;
export const getCategoryDistribution = async () => (await API.get(`${adminPath}/category-distribution`)).data;
export const getMonthlyTrends = async () => (await API.get(`${adminPath}/monthly-trends`)).data;
