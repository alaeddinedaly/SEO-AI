import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  CircularProgress,
  FormControl,
  Grid,
  MenuItem,
  Select,
  Stack,
  Typography,
} from "@mui/material";
import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";

import api from "../../services/api";
import type { KeywordRow, MetricCard, TrafficPoint } from "../../types";
import { formatNumber } from "../../utils/helpers";
import KeywordsTable from "./KeywordsTable";
import MetricsCards from "./MetricsCards";
import TrafficChart from "./TrafficChart";

const palette = ["#1976d2", "#ff9800", "#4caf50", "#f44336", "#9c27b0"];

interface TrafficSource {
  sessionSource: string;
  sessionMedium: string;
  sessions: number;
  percentage: number;
}

interface Website {
  id: number;
  domain: string;
  ga4_property_id: string | null;
  search_console_property_url: string | null;
}

const Overview = () => {
  const [websites, setWebsites] = useState<Website[]>([]);
  const [selectedWebsiteId, setSelectedWebsiteId] = useState<number | null>(null);
  const [traffic, setTraffic] = useState<TrafficPoint[]>([]);
  const [keywords, setKeywords] = useState<KeywordRow[]>([]);
  const [sources, setSources] = useState<TrafficSource[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadingWebsites, setLoadingWebsites] = useState(true);
  const [range, setRange] = useState("30d");
  const [error, setError] = useState("");

  const selectedWebsite = websites.find((w) => w.id === selectedWebsiteId);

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

  const fetchData = async () => {
    if (!selectedWebsiteId || !selectedWebsite) {
      setLoading(false);
      return;
    }

    if (!selectedWebsite.ga4_property_id || !selectedWebsite.search_console_property_url) {
      setError("Please configure GA4 Property ID and Search Console URL in Settings.");
      setLoading(false);
      return;
    }

    setLoading(true);
    setError("");
    try {
      const [trafficRes, keywordRes, sourceRes] = await Promise.all([
        api.get("/analytics/traffic", {
          params: { website_id: selectedWebsiteId },
        }),
        api.get("/search-console/keywords", {
          params: { website_id: selectedWebsiteId },
        }),
        api.get("/analytics/sources", {
          params: { website_id: selectedWebsiteId },
        }),
      ]);

      setTraffic(
        trafficRes.data.rows.map((row: any) => ({
          date: row.date,
          users: row.totalUsers,
          sessions: row.sessions,
          pageviews: row.screenPageViews,
          bounce_rate: row.bounceRate,
          avg_session_duration: row.averageSessionDuration,
        })),
      );
      setKeywords(keywordRes.data.keywords || []);
      setSources(sourceRes.data.traffic_sources || []);
    } catch (err: any) {
      setError(err.response?.data?.error || err.message || "Failed to load data");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchWebsites();
  }, []);

  useEffect(() => {
    if (selectedWebsiteId) {
      fetchData();
    }
  }, [range, selectedWebsiteId]);

  const metrics: MetricCard[] = useMemo(() => {
    const totalUsers = traffic.reduce((sum, point) => sum + point.users, 0);
    const totalSessions = traffic.reduce((sum, point) => sum + point.sessions, 0);
    return [
      { label: "Users", value: formatNumber(totalUsers), delta: 4.3, trend: "up" },
      { label: "Sessions", value: formatNumber(totalSessions), delta: 2.1, trend: "up" },
      { label: "Bounce Rate", value: `${traffic.at(-1)?.bounce_rate ?? 0}%`, delta: -1.2, trend: "down" },
      {
        label: "Avg Session",
        value: `${Math.round(traffic.at(-1)?.avg_session_duration ?? 0)}s`,
        delta: 1.5,
        trend: "up",
      },
    ];
  }, [traffic]);

  if (loadingWebsites) {
    return (
      <Stack alignItems="center" justifyContent="center" minHeight="60vh">
        <CircularProgress />
      </Stack>
    );
  }

  if (websites.length === 0) {
    return (
      <Box>
        <Alert severity="info" sx={{ mb: 3 }}>
          <Typography variant="h6" gutterBottom>
            No websites configured
          </Typography>
          <Typography variant="body2" gutterBottom>
            Add a website and configure your GA4 Property ID and Search Console URL to start viewing analytics.
          </Typography>
          <Button
            component={Link}
            to="/settings"
            variant="contained"
            sx={{ mt: 2 }}
          >
            Go to Settings
          </Button>
        </Alert>
      </Box>
    );
  }

  return (
    <Grid container spacing={3}>
      <Grid item xs={12}>
        <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
          <FormControl size="small" sx={{ minWidth: 250 }}>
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
        </Box>
        {error && (
          <Alert severity="warning" sx={{ mb: 2 }}>
            {error}
            <Button
              component={Link}
              to="/settings"
              size="small"
              sx={{ ml: 2 }}
            >
              Configure Now
            </Button>
          </Alert>
        )}
      </Grid>
      {loading ? (
        <Grid item xs={12}>
          <Stack alignItems="center" justifyContent="center" minHeight="40vh">
            <CircularProgress />
          </Stack>
        </Grid>
      ) : (
        <>
          <Grid item xs={12}>
            <MetricsCards metrics={metrics} />
          </Grid>
      <Grid item xs={12}>
        <TrafficChart data={traffic} selectedRange={range} onRangeChange={setRange} />
      </Grid>
      <Grid item xs={12} md={6}>
        <KeywordsTable rows={keywords} />
      </Grid>
      <Grid item xs={12} md={6}>
        <Card>
          <CardContent>
            <Typography variant="h6" fontWeight={700} mb={2}>
              Traffic Sources
            </Typography>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={sources}
                  dataKey="sessions"
                  nameKey="sessionSource"
                  cx="50%"
                  cy="50%"
                  outerRadius={110}
                  label
                >
                  {sources.map((_, index) => (
                    <Cell key={index} fill={palette[index % palette.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </Grid>
        </>
      )}
    </Grid>
  );
};

export default Overview;

