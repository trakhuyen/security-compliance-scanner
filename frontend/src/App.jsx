import React, { useEffect, useState } from "react";
import { getScans } from "./api";

function App() {
  const [scans, setScans] = useState([]);

  useEffect(() => {
    getScans()
      .then((data) => {
        console.log("Scans:", data);
        setScans(data);
      })
      .catch((error) => {
        console.error("Error fetching scans:", error);
      });
  }, []);

  return (
    <div>
      <ul>
        {scans.map((scan) => (
          <li key={scan.id}>{scan.id} | {scan.created_at}</li>
        ))}
      </ul>
    </div>
  );
}

export default App
