import { Navigate, Route, Routes } from "react-router-dom";

import Login from "./components/Auth/Login";
import Register from "./components/Auth/Register";
import DashboardLayout from "./components/Layout/DashboardLayout";
import Overview from "./components/Dashboard/Overview";
import RecommendationsList from "./components/Recommendations/RecommendationsList";
import Websites from "./components/Settings/Websites";
import { useAuth } from "./contexts/AuthContext";

const PrivateRoute = ({ children }: { children: JSX.Element }) => {
  const { user } = useAuth();
  if (!user) {
    return <Navigate to="/login" replace />;
  }
  return children;
};

function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route
        path="/"
        element={
          <PrivateRoute>
            <DashboardLayout />
          </PrivateRoute>
        }
      >
        <Route index element={<Overview />} />
        <Route path="recommendations" element={<RecommendationsList />} />
        <Route path="settings" element={<Websites />} />
      </Route>
    </Routes>
  );
}

export default App;

