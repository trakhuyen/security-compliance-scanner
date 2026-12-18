import React, { useEffect, useState } from "react";
import { getScans, createScan, getScan } from "./api";

function App() {
  const [scans, setScans] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [selectedScan, setSelectedScan] = useState(null);
  const [config, setConfig] = useState(JSON.stringify(
    {
    "ssh_root_login": false,
    "password_min_length": 15,
    "firewall_enabled": true,
    "audit_logging_enabled": true,
    "ntp_enabled": true
    },
    null,
    2
  ));

  const loadScans = async () => {
    try {
      setLoading(true);
      setError("");
      const updatedScans = await getScans();
      setScans(updatedScans);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadScans();
  }, []);

  const handleCreateScan = async () => {

    try {
      setLoading(true);
      setError("");
      const configObject = JSON.parse(config);
      await createScan(configObject);
      await loadScans();
    } catch (err) {
      setError(
        err instanceof SyntaxError
        ? `Invalid JSON: ${err.message}`
        : err.message
      );
    } finally {
      setLoading(false);
    }
  };
  
  const fetchScanDetails = async (scanId) => {
    try {
      setLoading(true);
      setError("");
      const scanDetails = await getScan(scanId);
      setSelectedScan(scanDetails);
      console.log(JSON.stringify(scanDetails, null, 2));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  const findings = selectedScan.findings ?? [];

  const passedCount = selectedScan.rules_evaluated - selectedScan.findings.length;


  const severityCounts = findings.reduce(
    (counts, finding) => {
      counts[finding.severity] =
        (counts[finding.severity] || 0) + 1;

      return counts;
    },
    {
      HIGH: 5,
      MEDIUM: 3,
      LOW: 1,
    }
  );

  const incompleteCoverage =
    selectedScan.rules_evaluated <
    selectedScan.rules_total;

  return (
    <>
      <textarea
        value={config}
        onChange={(e) => setConfig(e.target.value)}
        rows={10}
        cols={50}
      />
      <br />
      <button
        type="button"
        onClick={handleCreateScan}
        disabled={loading}
      >
        {loading ? "Creating Scan..." : "Create Scan"}
      </button>
      {loading && <p>Loading...</p>}
      {error && <p style={{ color: "red" }}>{error}</p>}
      <h2>Scans History</h2>
      <ul>
        {scans.map((scan) => (
          <li key={scan.id}>
            ID: {scan.id}, Created At: {scan.created_at} | <button onClick={() => fetchScanDetails(scan.id)}>View Details</button>
          </li>
        ))}
      </ul>
    </>
  );
}

export default App
