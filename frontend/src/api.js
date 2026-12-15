const API_BASE_URL = 'http://localhost:8000';

export async function getScans() {
  const response = await fetch(`${API_BASE_URL}/scans`);

  if (!response.ok) {
    throw new Error("Failed to fetch scans");
  }

  return response.json();
}

export async function createScan(config) {
  const response = await fetch(`${API_BASE_URL}/scan`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      ...config
    }),
  });

  const data = await response.json();
  if (!response.ok) {
    let message;

    if (Array.isArray(data.detail)) {
      message = data.detail
        .map((err) => {
          const field = err.loc[err.loc.length - 1];
          return `${field}: ${err.msg}`;
        })
        .join(", ");
    } else {
      message = data.detail;
    }

    throw new Error(message);
  }
  return data;
}

export async function getScan(scanId) {
  const response = await fetch(`${API_BASE_URL}/scan/${scanId}`);

  if (!response.ok) {
    throw new Error("Failed to fetch scan");
  }

  return response.json();
}