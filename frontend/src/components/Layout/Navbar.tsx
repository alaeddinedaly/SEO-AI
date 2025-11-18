import { AppBar, Avatar, Box, Button, Toolbar, Typography } from "@mui/material";

import { useAuth } from "../../contexts/AuthContext";

const Navbar = () => {
  const { user, logout } = useAuth();
  return (
    <AppBar position="static" color="transparent" elevation={0}>
      <Toolbar sx={{ justifyContent: "space-between" }}>
        <Typography variant="h6" fontWeight={700}>
          SEO-IA Dashboard
        </Typography>
        <Box display="flex" alignItems="center" gap={2}>
          <Avatar>{user?.email?.[0]?.toUpperCase()}</Avatar>
          <Typography variant="body2">{user?.email}</Typography>
          <Button variant="outlined" size="small" onClick={logout}>
            Logout
          </Button>
        </Box>
      </Toolbar>
    </AppBar>
  );
};

export default Navbar;

