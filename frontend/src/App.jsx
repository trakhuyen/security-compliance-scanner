import React, { useEffect, useState } from "react";
import { getScans } from "./api";

function App() {

  useEffect(() => {
    getScans()
      .then((data) => {
        console.log("Scans:", data);
      })
      .catch((error) => {
        console.error("Error fetching scans:", error);
      });
  }, []);

  return (
    <div>
      <h1>Security Compliance Scanner</h1>
    </div>
  );
}

export default App
