import DownloadIcon from "@mui/icons-material/Download";
import {
  Box,
  Button,
  Card,
  CardContent,
  FormControl,
  InputLabel,
  MenuItem,
  Select,
  Stack,
  Typography,
} from "@mui/material";
import { useMemo, useState } from "react";
import {
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import type { TrafficPoint } from "../../types";

interface TrafficChartProps {
  data: TrafficPoint[];
  onRangeChange: (range: string) => void;
  selectedRange: string;
}

const ranges = [
  { label: "Last 7 days", value: "7d" },
  { label: "Last 30 days", value: "30d" },
  { label: "Last 90 days", value: "90d" },
];

const metrics = [
  { label: "Users", value: "users" },
  { label: "Sessions", value: "sessions" },
];

const TrafficChart = ({ data, onRangeChange, selectedRange }: TrafficChartProps) => {
  const [metric, setMetric] = useState(metrics[0].value);

  const formattedData = useMemo(
    () =>
      data.map((point) => ({
        date: point.date,
        value: point[metric as keyof TrafficPoint] as number,
      })),
    [data, metric],
  );

  const handleExport = () => {
    const rows = ["date,value", ...formattedData.map((item) => `${item.date},${item.value}`)];
    const csvBlob = new Blob([rows.join("\n")], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(csvBlob);
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", `traffic-${metric}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <Card>
      <CardContent>
        <Stack direction={{ xs: "column", md: "row" }} justifyContent="space-between">
          <Typography variant="h6" fontWeight={700}>
            Traffic Trends
          </Typography>
          <Stack direction="row" spacing={2}>
            <FormControl size="small">
              <InputLabel>Date range</InputLabel>
              <Select
                label="Date range"
                value={selectedRange}
                onChange={(event) => onRangeChange(event.target.value)}
              >
                {ranges.map((range) => (
                  <MenuItem key={range.value} value={range.value}>
                    {range.label}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
            <FormControl size="small">
              <InputLabel>Metric</InputLabel>
              <Select
                label="Metric"
                value={metric}
                onChange={(event) => setMetric(event.target.value)}
              >
                {metrics.map((item) => (
                  <MenuItem key={item.value} value={item.value}>
                    {item.label}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
            <Button
              variant="outlined"
              startIcon={<DownloadIcon fontSize="small" />}
              onClick={handleExport}
            >
              Export
            </Button>
          </Stack>
        </Stack>
        <Box height={320}>
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={formattedData}>
              <XAxis dataKey="date" />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="value" stroke="#1976d2" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </Box>
      </CardContent>
    </Card>
  );
};

export default TrafficChart;

