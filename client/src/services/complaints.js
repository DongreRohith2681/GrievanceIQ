import API from "./api";

export const getDashboardStats = async () => {
  const { data } = await API.get("/complaints/stats");
  return data;
};

export const getRecentComplaints = async () => {
  const { data } = await API.get("/complaints/recent");
  return data;
};
