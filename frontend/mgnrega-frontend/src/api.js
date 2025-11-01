// src/api.js
import axios from "axios";

const API_BASE_URL = "http://127.0.0.1:5000";

export const fetchDistrictData = async (districtId = "123") => {
  try {
    const response = await axios.get(`${API_BASE_URL}/api/district/${districtId}`);
    return response.data.records || [];
  } catch (error) {
    console.error("Error fetching data:", error);
    return [];
  }
};
