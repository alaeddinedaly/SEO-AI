import { Box, Typography } from "@mui/material";

const Footer = () => (
  <Box component="footer" py={2} textAlign="center">
    <Typography variant="caption" color="text.secondary">
      © {new Date().getFullYear()} SEO-IA Dashboard
    </Typography>
  </Box>
);

export default Footer;

