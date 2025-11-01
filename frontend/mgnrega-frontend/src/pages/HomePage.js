import React from "react";
import { Typography, Button } from "@mui/material";
import { useNavigate } from "react-router-dom";

export default function HomePage() {
  const navigate = useNavigate();

  return (
    <div style={{ textAlign: "center", marginTop: "50px" }}>
      <Typography variant="h4" gutterBottom>
        MGNREGA District Dashboard
      </Typography>
      <Typography variant="body1">
        Select your district to view performance data.
      </Typography>
      <Button
        variant="contained"
        sx={{ marginTop: 3 }}
        onClick={() => navigate("/district/1")}
      >
        View Example District
      </Button>
    </div>
  );
}
