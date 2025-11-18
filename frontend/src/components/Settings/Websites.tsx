import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  IconButton,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TextField,
  Typography,
} from "@mui/material";
import AddIcon from "@mui/icons-material/Add";
import EditIcon from "@mui/icons-material/Edit";
import DeleteIcon from "@mui/icons-material/Delete";
import { useEffect, useState } from "react";

import api from "../../services/api";

interface Website {
  id: number;
  domain: string;
  ga4_property_id: string | null;
  search_console_property_url: string | null;
  is_active: boolean;
  created_at: string | null;
}

const Websites = () => {
  const [websites, setWebsites] = useState<Website[]>([]);
  const [loading, setLoading] = useState(true);
  const [open, setOpen] = useState(false);
  const [editing, setEditing] = useState<Website | null>(null);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const [formData, setFormData] = useState({
    domain: "",
    ga4_property_id: "",
    search_console_property_url: "",
  });

  const fetchWebsites = async () => {
    try {
      const { data } = await api.get<{ websites: Website[] }>("/websites");
      setWebsites(data.websites);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchWebsites();
  }, []);

  const handleOpen = (website?: Website) => {
    if (website) {
      setEditing(website);
      setFormData({
        domain: website.domain,
        ga4_property_id: website.ga4_property_id || "",
        search_console_property_url: website.search_console_property_url || "",
      });
    } else {
      setEditing(null);
      setFormData({
        domain: "",
        ga4_property_id: "",
        search_console_property_url: "",
      });
    }
    setOpen(true);
    setError("");
    setSuccess("");
  };

  const handleClose = () => {
    setOpen(false);
    setEditing(null);
    setFormData({
      domain: "",
      ga4_property_id: "",
      search_console_property_url: "",
    });
  };

  const handleSubmit = async () => {
    try {
      setError("");
      if (editing) {
        await api.put(`/websites/${editing.id}`, formData);
        setSuccess("Website updated successfully!");
      } else {
        await api.post("/websites", formData);
        setSuccess("Website created successfully!");
      }
      await fetchWebsites();
      setTimeout(() => {
        handleClose();
      }, 1000);
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm("Are you sure you want to delete this website?")) return;
    try {
      await api.delete(`/websites/${id}`);
      setSuccess("Website deleted successfully!");
      await fetchWebsites();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  return (
    <Box>
      <Stack direction="row" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4" fontWeight={700}>
          Manage Websites
        </Typography>
        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={() => handleOpen()}
        >
          Add Website
        </Button>
      </Stack>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }} onClose={() => setError("")}>
          {error}
        </Alert>
      )}
      {success && (
        <Alert severity="success" sx={{ mb: 2 }} onClose={() => setSuccess("")}>
          {success}
        </Alert>
      )}

      <Card>
        <CardContent>
          <TableContainer>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Domain</TableCell>
                  <TableCell>GA4 Property ID</TableCell>
                  <TableCell>Search Console URL</TableCell>
                  <TableCell align="right">Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {websites.length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={4} align="center">
                      <Typography variant="body2" color="text.secondary" py={3}>
                        No websites configured. Add one to get started!
                      </Typography>
                    </TableCell>
                  </TableRow>
                ) : (
                  websites.map((website) => (
                    <TableRow key={website.id}>
                      <TableCell>{website.domain}</TableCell>
                      <TableCell>
                        {website.ga4_property_id || (
                          <Typography variant="body2" color="text.secondary">
                            Not configured
                          </Typography>
                        )}
                      </TableCell>
                      <TableCell>
                        {website.search_console_property_url || (
                          <Typography variant="body2" color="text.secondary">
                            Not configured
                          </Typography>
                        )}
                      </TableCell>
                      <TableCell align="right">
                        <IconButton
                          size="small"
                          onClick={() => handleOpen(website)}
                          color="primary"
                        >
                          <EditIcon />
                        </IconButton>
                        <IconButton
                          size="small"
                          onClick={() => handleDelete(website.id)}
                          color="error"
                        >
                          <DeleteIcon />
                        </IconButton>
                      </TableCell>
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>
          </TableContainer>
        </CardContent>
      </Card>

      <Dialog open={open} onClose={handleClose} maxWidth="sm" fullWidth>
        <DialogTitle>
          {editing ? "Edit Website" : "Add New Website"}
        </DialogTitle>
        <DialogContent>
          <Stack spacing={2} mt={1}>
            {error && <Alert severity="error">{error}</Alert>}
            {success && <Alert severity="success">{success}</Alert>}
            <TextField
              label="Domain"
              fullWidth
              required
              value={formData.domain}
              onChange={(e) =>
                setFormData({ ...formData, domain: e.target.value })
              }
              placeholder="example.com"
              helperText="Enter your website domain (e.g., example.com)"
            />
            <TextField
              label="GA4 Property ID"
              fullWidth
              value={formData.ga4_property_id}
              onChange={(e) =>
                setFormData({ ...formData, ga4_property_id: e.target.value })
              }
              placeholder="123456789"
              helperText="Find this in Google Analytics 4 → Admin → Property Settings"
            />
            <TextField
              label="Search Console Property URL"
              fullWidth
              value={formData.search_console_property_url}
              onChange={(e) =>
                setFormData({
                  ...formData,
                  search_console_property_url: e.target.value,
                })
              }
              placeholder="https://example.com/"
              helperText="Full URL format: https://example.com/ (must match Search Console property)"
            />
          </Stack>
        </DialogContent>
        <DialogActions>
          <Button onClick={handleClose}>Cancel</Button>
          <Button onClick={handleSubmit} variant="contained">
            {editing ? "Update" : "Create"}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default Websites;

