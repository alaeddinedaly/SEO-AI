import { Box, CssBaseline } from "@mui/material";
import { Outlet } from "react-router-dom";

import Footer from "./Footer";
import Navbar from "./Navbar";
import Sidebar from "./Sidebar";

const DashboardLayout = () => (
  <Box sx={{ display: "flex", minHeight: "100vh", bgcolor: "grey.100" }}>
    <CssBaseline />
    <Sidebar />
    <Box sx={{ flex: 1, display: "flex", flexDirection: "column" }}>
      <Navbar />
      <Box component="main" sx={{ flex: 1, p: 3 }}>
        <Outlet />
      </Box>
      <Footer />
    </Box>
  </Box>
);

export default DashboardLayout;

