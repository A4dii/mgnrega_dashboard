import React from "react";
import { Typography, Button } from "@mui/material";
import { useNavigate, useParams } from "react-router-dom";

export default function DistrictPage() {
  const navigate = useNavigate();
  const { districtId } = useParams();

  return (
    <div style={{ textAlign: "center", marginTop: "50px" }}>
      <Typography variant="h4" gutterBottom>
        District ID: {districtId}
      </Typography>
      <Typography variant="body1">
        Performance data will be displayed here.
      </Typography>
      <Button variant="outlined" sx={{ marginTop: 3 }} onClick={() => navigate("/")}>
        Back to Home
      </Button>
    </div>
  );
}
