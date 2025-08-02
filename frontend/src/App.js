import React, { useState } from "react";
import "./App.css";
import logo from "./hollybox_logo_hd.png"; // ✅ Import logo

function App() {
  const [movie, setMovie] = useState("");
  const [recommendations, setRecommendations] = useState([]);
  const [error, setError] = useState("");

  const handleSearch = async () => {
    try {
      const response = await fetch(`http://127.0.0.1:8000/recommend?movie=${movie}`);
      if (!response.ok) throw new Error("Movie not found or server error.");
      const data = await response.json();
      setRecommendations(data.recommendations || []);
      setError("");
    } catch (err) {
      setError(err.message);
      setRecommendations([]);
    }
  };

  return (
    <div className="App">
      <img
        src={logo}
        alt="HollyBox Logo"
        style={{ width: "150px", marginBottom: "10px" }} // ✅ Optional styling
      />
      <h1>HollyBox</h1>

      <input
        type="text"
        placeholder="Enter a movie name"
        value={movie}
        onChange={(e) => setMovie(e.target.value)}
      />
      <button onClick={handleSearch}>Search</button>

      {error && <div className="error">{error}</div>} {/* ✅ Show error message */}

      <div className="recommendations">
        {recommendations.map((rec, index) => (
          <div key={index} className="recommendation-item">
            {rec.title}
          </div>
        ))}
      </div>
    </div>
  );
}

export default App;
