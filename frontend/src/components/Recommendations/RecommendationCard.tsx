import {
  Box,
  Card,
  CardContent,
  Chip,
  Stack,
  Typography,
} from "@mui/material";

import type { Recommendation } from "../../types";

const priorityColors = {
  high: "error",
  medium: "warning",
  low: "success",
} as const;

interface RecommendationCardProps {
  recommendation: Recommendation;
}

const RecommendationCard = ({ recommendation }: RecommendationCardProps) => (
  <Card variant="outlined">
    <CardContent>
      <Stack direction="row" justifyContent="space-between" alignItems="center">
        <Typography variant="h6">{recommendation.title}</Typography>
        <Chip
          label={recommendation.priority.toUpperCase()}
          color={priorityColors[recommendation.priority]}
          size="small"
        />
      </Stack>
      <Typography variant="body2" color="text.secondary" mt={1} mb={2}>
        {recommendation.description}
      </Typography>
      <Box display="flex" gap={1} flexWrap="wrap">
        <Chip label={recommendation.category} size="small" />
        <Chip
          label={`Impact: ${recommendation.estimated_impact}`}
          size="small"
          variant="outlined"
        />
      </Box>
    </CardContent>
  </Card>
);

export default RecommendationCard;

