import { BrowserRouter as Router, Navigate, Route, Routes } from "react-router-dom";
import Home from "./pages/Home";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Unauthorized from "./pages/Unauthorized";
import ProtectedRoute from "./components/ProtectedRoute";
import CitizenDashboard from "./pages/citizen/CitizenDashboard";
import CreateComplaint from "./pages/citizen/CreateComplaint";
import MyComplaints from "./pages/citizen/MyComplaints";
import TrackComplaint from "./pages/citizen/TrackComplaint";
import ComplaintDetails from "./pages/citizen/ComplaintDetails";
import CitizenAccount from "./pages/citizen/CitizenAccount";
import OfficerDashboard from "./pages/officer/OfficerDashboard";
import OfficerComplaintDetails from "./pages/officer/OfficerComplaintDetails";
import AdminDashboard from "./pages/admin/AdminDashboard";
import AdminComplaints from "./pages/admin/AdminComplaints";
import AdminComplaintDetails from "./pages/admin/AdminComplaintDetails";
import DashboardLayout from "./layouts/DashboardLayout";
import AdminLayout from "./layouts/AdminLayout";
import AdminUsers from "./pages/admin/AdminUsers";
import AdminUserDetails from "./pages/admin/AdminUserDetails";
import AdminOfficers from "./pages/admin/AdminOfficers";
import AdminReports from "./pages/admin/AdminReports";
import AdminSettings from "./pages/admin/AdminSettings";
import OfficerPerformanceDashboard from "./pages/admin/OfficerPerformanceDashboard";

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/unauthorized" element={<Unauthorized />} />
        <Route element={<ProtectedRoute allowedRoles={["citizen"]} />}>
          <Route path="/citizen" element={<DashboardLayout />}>
            <Route index element={<Navigate to="dashboard" replace />} />
            <Route path="dashboard" element={<CitizenDashboard />} />
            <Route path="complaints/new" element={<CreateComplaint />} />
            <Route path="complaints" element={<MyComplaints />} />
            <Route path="complaints/:complaintId" element={<ComplaintDetails />} />
            <Route path="track" element={<TrackComplaint />} />
            <Route path="profile" element={<CitizenAccount />} />
            <Route path="settings" element={<CitizenAccount />} />
          </Route>
        </Route>
        <Route element={<ProtectedRoute allowedRoles={["officer"]} />}>
          <Route path="/officer/dashboard" element={<OfficerDashboard />} />
          <Route path="/officer/complaints/:complaintId" element={<OfficerComplaintDetails />} />
        </Route>
        <Route element={<ProtectedRoute allowedRoles={["admin"]} />}>
          <Route path="/admin" element={<AdminLayout />}>
            <Route index element={<Navigate to="dashboard" replace />} />
            <Route path="dashboard" element={<AdminDashboard />} />
            <Route path="complaints" element={<AdminComplaints />} />
            <Route path="complaints/:complaintId" element={<AdminComplaintDetails />} />
            <Route path="users" element={<AdminUsers />} />
            <Route path="users/:userId" element={<AdminUserDetails />} />
            <Route path="officers" element={<AdminOfficers />} />
            <Route path="reports" element={<AdminReports />} />
            <Route path="settings" element={<AdminSettings />} />
            <Route path="officer-performance" element={<OfficerPerformanceDashboard />} />
          </Route>
        </Route>
      </Routes>
    </Router>
  );
}

export default App;
