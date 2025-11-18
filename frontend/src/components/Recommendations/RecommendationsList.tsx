import RefreshIcon from "@mui/icons-material/Refresh";
import {
  Alert,
  Box,
  Button,
  CircularProgress,
  FormControl,
  Grid,
  MenuItem,
  Select,
  Stack,
  Typography,
} from "@mui/material";
import { useEffect, useState } from "react";

import api from "../../services/api";
import type { Recommendation } from "../../types";
import RecommendationCard from "./RecommendationCard";

interface Website {
  id: number;
  domain: string;
}

const RecommendationsList = () => {
  const [websites, setWebsites] = useState<Website[]>([]);
  const [selectedWebsiteId, setSelectedWebsiteId] = useState<number | null>(null);
  const [items, setItems] = useState<Recommendation[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadingWebsites, setLoadingWebsites] = useState(true);

  const fetchWebsites = async () => {
    try {
      const { data } = await api.get<{ websites: Website[] }>("/websites");
      setWebsites(data.websites);
      if (data.websites.length > 0) {
        setSelectedWebsiteId(data.websites[0].id);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoadingWebsites(false);
    }
  };

  const loadRecommendations = async () => {
    if (!selectedWebsiteId) {
      setLoading(false);
      return;
    }
    setLoading(true);
    try {
      const { data } = await api.get("/recommendations", {
        params: { website_id: selectedWebsiteId },
      });
      setItems(data.recommendations || []);
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const regenerate = async () => {
    if (!selectedWebsiteId) return;
    setLoading(true);
    try {
      await api.post("/recommendations/generate", { website_id: selectedWebsiteId });
      await loadRecommendations();
    } catch (error) {
      console.error(error);
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchWebsites();
  }, []);

  useEffect(() => {
    if (selectedWebsiteId) {
      loadRecommendations();
    }
  }, [selectedWebsiteId]);

  if (loadingWebsites) {
    return (
      <Stack alignItems="center" justifyContent="center" minHeight="50vh">
        <CircularProgress />
      </Stack>
    );
  }

  if (websites.length === 0) {
    return (
      <Alert severity="info">
        <Typography variant="h6" gutterBottom>
          No websites configured
        </Typography>
        <Typography variant="body2">
          Add a website in Settings to generate recommendations.
        </Typography>
      </Alert>
    );
  }

  return (
    <Box>
      <Stack direction={{ xs: "column", md: "row" }} justifyContent="space-between" mb={3} spacing={2}>
        <Box>
          <Typography variant="h5" fontWeight={700}>
            AI Recommendations
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Prioritized insights tailored to your data.
          </Typography>
        </Box>
        <Stack direction="row" spacing={2} alignItems="center">
          <FormControl size="small" sx={{ minWidth: 200 }}>
            <Select
              value={selectedWebsiteId || ""}
              onChange={(e) => setSelectedWebsiteId(Number(e.target.value))}
              displayEmpty
            >
              {websites.map((website) => (
                <MenuItem key={website.id} value={website.id}>
                  {website.domain}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
          <Button
            variant="contained"
            startIcon={<RefreshIcon />}
            onClick={regenerate}
            disabled={loading || !selectedWebsiteId}
          >
            Generate
          </Button>
        </Stack>
      </Stack>
      {loading ? (
        <Stack alignItems="center" justifyContent="center" minHeight="40vh">
          <CircularProgress />
        </Stack>
      ) : items.length === 0 ? (
        <Alert severity="info">
          No recommendations yet. Click "Generate" to create AI-powered SEO recommendations.
        </Alert>
      ) : (
        <Grid container spacing={2}>
          {items.map((item) => (
            <Grid item xs={12} key={item.title}>
              <RecommendationCard recommendation={item} />
            </Grid>
          ))}
        </Grid>
      )}
    </Box>
  );
};

export default RecommendationsList;

