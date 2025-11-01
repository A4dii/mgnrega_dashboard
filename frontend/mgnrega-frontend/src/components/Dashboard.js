import React, { useEffect, useState } from "react";
import axios from "axios";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Legend,
} from "recharts";

const Dashboard = () => {
  const [data, setData] = useState([]);
  const [stateList, setStateList] = useState([]);
  const [districtList, setDistrictList] = useState([]);
  const [selectedState, setSelectedState] = useState("");
  const [selectedDistrict, setSelectedDistrict] = useState("");

  const [trendData, setTrendData] = useState([]);

    const fetchTrendData = async (districtId) => {
    const res = await axios.get(`${BASE_URL}/local/district/${districtId}/trend`);
    setTrendData(res.data.trend);
    };


  const BASE_URL = "http://127.0.0.1:5000/api";

  const fetchStates = async () => {
    try {
      console.log("[DEBUG] Fetching states...");
      const response = await axios.get(`${BASE_URL}/states`);
      console.log("[DEBUG] States response:", response.data);
      setStateList(response.data);
    } catch (error) {
      console.error("[ERROR] Fetching states failed:", error);
    }
  };

const fetchDistrictData = async (districtId) => {
  try {
    console.log("Fetching local data for", districtId);
    const response = await axios.get(`${BASE_URL}/local/district/${districtId}`);
    const records = response.data.records || [];
    console.log("✅ API returned records:", records);

    if (!records.length) {
      console.warn("⚠️ No records found for this district");
      setData([]);
      return;
    }

    const months = ["Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec","Jan","Feb","Mar"];
    const sortedData = records.sort(
      (a, b) => months.indexOf(a.month) - months.indexOf(b.month)
    );

    console.log(`✅ Sorted ${sortedData.length} records`);
    setData(sortedData);
  } catch (error) {
    console.error("❌ Error fetching district data:", error);
  }
};

  useEffect(() => {
    fetchStates();
  }, []);

  const handleStateChange = async (e) => {
    const state = e.target.value;
    console.log("[DEBUG] State selected:", state);
    setSelectedState(state);
    setSelectedDistrict("");
    setData([]);
    setDistrictList([]);

    if (state) {
      console.log("[DEBUG] Fetching districts for state:", state);
      try {
        const response = await axios.get(`${BASE_URL}/districts/${state}`);
        console.log("[DEBUG] Districts response:", response.data);
        setDistrictList(response.data);
      } catch (error) {
        console.error("[ERROR] Fetching districts failed:", error);
      }
    } else {
      console.log("[DEBUG] No state selected — clearing district list");
    }
  };

  const handleDistrictChange = (e) => {
    const district = e.target.value;
    console.log("[DEBUG] District selected:", district);
    setSelectedDistrict(district);
    if (district) {
      fetchDistrictData(district);
      fetchTrendData(district);
    } else {
      console.log("[DEBUG] No district selected");
    }
  };

  return (
    <div className="p-6 font-sans">
      <h1 className="text-2xl font-bold mb-4">
        MGNREGA District Performance, Check Your District
    </h1>

      {/* --- Filters --- */}
      <div className="flex gap-4 mb-6">
        <div>
          <label className="font-semibold">State: </label>
          <select
            className="border p-2 rounded"
            value={selectedState}
            onChange={handleStateChange}
          >
            <option value="">Select a State</option>
            {stateList.map((state) => (
              <option key={state.id} value={state.id}>
                {state.name}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="font-semibold">District: </label>
          <select
            className="border p-2 rounded"
            value={selectedDistrict}
            onChange={handleDistrictChange}
          >
            <option value="">Select a District</option>
            {districtList.map((district, idx) => (
              <option key={idx} value={district}>
                {district}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* --- Data Table --- */}
      {data.length > 0 ? (
        <>
          <table className="border-collapse border border-gray-300 w-full mb-6 text-sm">
        <thead className="bg-gray-100">
            <tr>
            <th className="border p-2">Month</th>
            <th className="border p-2">Financial Year</th>
            <th className="border p-2">State</th>
            <th className="border p-2">District</th>
            <th className="border p-2">Approved Labour Budget</th>
            <th className="border p-2">Average Wage Rate</th>
            <th className="border p-2">Average Days of Employment</th>
            <th className="border p-2">Total Expenditure</th>
            </tr>
        </thead>
        <tbody>
            {data.map((item, i) => (
            <tr key={i}>
                <td className="border p-2">{item.month}</td>
                <td className="border p-2">{item.fin_year}</td>
                <td className="border p-2">{item.state_name}</td>
                <td className="border p-2">{item.district_name}</td>
                <td className="border p-2">{item.Approved_Labour_Budget}</td>
                <td className="border p-2">{item.Average_Wage_rate_per_day_per_person}</td>
                <td className="border p-2">{item.Average_days_of_employment_provided_per_Household}</td>
                <td className="border p-2">{item.Total_Exp}</td>
            </tr>
            ))}
        </tbody>
        </table>


          {/* --- Chart --- */}
          <h2 className="text-xl font-semibold mb-2">
            Average Wage Rate vs Employment Days
            </h2>
            <LineChart width={800} height={400} data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="month" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Line
                type="monotone"
                dataKey="Average_Wage_rate_per_day_per_person"
                stroke="#82ca9d"
                name="Avg Wage Rate"
            />
            <Line
                type="monotone"
                dataKey="Average_days_of_employment_provided_per_Household"
                stroke="#8884d8"
                name="Avg Employment Days"
            />
            </LineChart>

            <h2 className="text-xl font-semibold mb-2 mt-8">
            District Trend (Simulated Past Performance)
            </h2>
            <LineChart width={800} height={300} data={trendData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="month" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="works_completed" stroke="#8884d8" name="Works Completed" />
            <Line type="monotone" dataKey="avg_wage" stroke="#82ca9d" name="Avg Wage" />
            </LineChart>


        </>
      ) : (
        <p className="text-gray-600">Select a district to view data.</p>
      )}
    </div>
  );
};

export default Dashboard;
