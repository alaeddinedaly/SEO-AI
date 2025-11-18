import SearchIcon from "@mui/icons-material/Search";
import {
  Box,
  Card,
  CardContent,
  IconButton,
  InputAdornment,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TablePagination,
  TableRow,
  TextField,
  Tooltip,
} from "@mui/material";
import { useMemo, useState } from "react";

import type { KeywordRow } from "../../types";

interface KeywordsTableProps {
  rows: KeywordRow[];
}

const colorForCtr = (value: number) => {
  if (value < 2) return "error.main";
  if (value < 5) return "warning.main";
  return "success.main";
};

const colorForPosition = (value: number) => {
  if (value < 10) return "success.main";
  if (value < 20) return "warning.main";
  return "error.main";
};

const KeywordsTable = ({ rows }: KeywordsTableProps) => {
  const [page, setPage] = useState(0);
  const [rowsPerPage, setRowsPerPage] = useState(10);
  const [search, setSearch] = useState("");

  const filteredRows = useMemo(
    () => rows.filter((row) => row.query.toLowerCase().includes(search.toLowerCase())),
    [rows, search],
  );

  return (
    <Card>
      <CardContent>
        <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
          <TextField
            placeholder="Search keyword"
            size="small"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            InputProps={{
              startAdornment: (
                <InputAdornment position="start">
                  <SearchIcon fontSize="small" />
                </InputAdornment>
              ),
            }}
          />
        </Box>
        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell>Keyword</TableCell>
                <TableCell>Clicks</TableCell>
                <TableCell>Impressions</TableCell>
                <TableCell>CTR</TableCell>
                <TableCell>Position</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {filteredRows
                .slice(page * rowsPerPage, page * rowsPerPage + rowsPerPage)
                .map((row) => (
                  <TableRow hover key={row.query}>
                    <TableCell>{row.query}</TableCell>
                    <TableCell>{row.clicks}</TableCell>
                    <TableCell>{row.impressions}</TableCell>
                    <TableCell sx={{ color: colorForCtr(row.ctr) }}>
                      {row.ctr.toFixed(2)}%
                    </TableCell>
                    <TableCell sx={{ color: colorForPosition(row.position) }}>
                      {row.position.toFixed(1)}
                    </TableCell>
                  </TableRow>
                ))}
            </TableBody>
          </Table>
        </TableContainer>
        <TablePagination
          component="div"
          count={filteredRows.length}
          page={page}
          onPageChange={(_, value) => setPage(value)}
          rowsPerPage={rowsPerPage}
          onRowsPerPageChange={(event) => {
            setRowsPerPage(parseInt(event.target.value, 10));
            setPage(0);
          }}
          rowsPerPageOptions={[10, 25, 50, 100]}
        />
      </CardContent>
    </Card>
  );
};

export default KeywordsTable;

