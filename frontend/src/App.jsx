import { useState } from "react";
import "./App.css";

const API = "http://127.0.0.1:8000";

function App() {
  const [appName, setAppName] = useState("");
  const [env, setEnv] = useState("");
  const [keyName, setKeyName] = useState("");
  const [value, setValue] = useState("");

  const [createResult, setCreateResult] = useState(null);
  const [currentConfig, setCurrentConfig] = useState(null);
  const [history, setHistory] = useState(null);
  const [error, setError] = useState(null);

  const validateBase = () => {
    if (!appName || !env) {
      setError("App Name and Environment are required");
      return false;
    }
    return true;
  };

  const createConfig = async () => {
    if (!appName || !env || !keyName || !value) {
      setError("All fields are required to create config");
      return;
    }

    setError(null);

    const res = await fetch(`${API}/configs`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        app_name: appName,
        environment: env,
        key: keyName,
        value: value
      })
    });

    const data = await res.json();
    setCreateResult(data);
    fetchConfig();
    fetchHistory();
  };

  const fetchConfig = async () => {
    if (!validateBase()) return;

    setError(null);

    const res = await fetch(`${API}/configs/${appName}/${env}`);
    const data = await res.json();
    setCurrentConfig(data);
  };

  const fetchHistory = async () => {
    if (!validateBase()) return;

    setError(null);

    const res = await fetch(`${API}/configs/${appName}/${env}/history`);
    const data = await res.json();
    setHistory(data);
  };

  const rollback = async (version) => {
    if (!validateBase()) return;

    await fetch(
      `${API}/configs/${appName}/${env}/rollback/${version}`,
      { method: "POST" }
    );

    fetchConfig();
    fetchHistory();
  };

  return (
    <div className="container">
      <h2>Configuration Admin Dashboard</h2>

      <input
        placeholder="App Name (e.g. payment-service)"
        value={appName}
        onChange={(e) => setAppName(e.target.value)}
      />

      <input
        placeholder="Environment (e.g. prod, dev)"
        value={env}
        onChange={(e) => setEnv(e.target.value)}
      />

      <input
        placeholder="Config Key (e.g. timeout)"
        value={keyName}
        onChange={(e) => setKeyName(e.target.value)}
      />

      <input
        placeholder="Config Value (e.g. 60)"
        value={value}
        onChange={(e) => setValue(e.target.value)}
      />

      <div style={{ marginTop: 10 }}>
        <button onClick={createConfig}>Create Config</button>
        <button className="secondary" onClick={fetchConfig}>
          Fetch Current
        </button>
        <button className="secondary" onClick={fetchHistory}>
          View History
        </button>
      </div>

      {error && (
        <div className="card" style={{ color: "red" }}>
          {error}
        </div>
      )}

      {createResult && (
        <div className="card">
          <h3>Create Result</h3>
          <pre>{JSON.stringify(createResult, null, 2)}</pre>
        </div>
      )}

      {currentConfig && (
        <div className="card">
          <h3>Current Config</h3>
          <pre>{JSON.stringify(currentConfig, null, 2)}</pre>
        </div>
      )}

      {history && (
        <div className="card">
          <h3>Version History</h3>

          {Object.keys(history.history)
            .sort((a, b) => b - a)
            .map((v) => (
              <div key={v} style={{ marginBottom: 15 }}>
                <b>Version {v}</b>
                <pre>{JSON.stringify(history.history[v], null, 2)}</pre>
                <button
                  className="secondary"
                  onClick={() => rollback(v)}
                >
                  Rollback to {v}
                </button>
              </div>
            ))}
        </div>
      )}
    </div>
  );
}

export default App;
