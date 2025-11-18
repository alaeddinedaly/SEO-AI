import ArrowDownwardIcon from "@mui/icons-material/ArrowDownward";
import ArrowUpwardIcon from "@mui/icons-material/ArrowUpward";
import TrendingFlatIcon from "@mui/icons-material/TrendingFlat";
import {
  Card,
  CardContent,
  Grid,
  Stack,
  Typography,
  useTheme,
} from "@mui/material";

import type { MetricCard } from "../../types";

interface MetricsCardsProps {
  metrics: MetricCard[];
}

const MetricsCards = ({ metrics }: MetricsCardsProps) => {
  const theme = useTheme();
  const icons = {
    up: <ArrowUpwardIcon color="success" fontSize="small" />,
    down: <ArrowDownwardIcon color="error" fontSize="small" />,
    flat: <TrendingFlatIcon color="warning" fontSize="small" />,
  };

  return (
    <Grid container spacing={2}>
      {metrics.map((metric) => (
        <Grid item xs={12} md={3} key={metric.label}>
          <Card>
            <CardContent>
              <Typography variant="body2" color="text.secondary">
                {metric.label}
              </Typography>
              <Typography variant="h4" fontWeight={700}>
                {metric.value}
              </Typography>
              <Stack direction="row" alignItems="center" spacing={1}>
                {icons[metric.trend]}
                <Typography
                  variant="body2"
                  color={
                    metric.trend === "up"
                      ? theme.palette.success.main
                      : metric.trend === "down"
                      ? theme.palette.error.main
                      : theme.palette.warning.main
                  }
                >
                  {metric.delta}%
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  vs prev period
                </Typography>
              </Stack>
            </CardContent>
          </Card>
        </Grid>
      ))}
    </Grid>
  );
};

export default MetricsCards;

