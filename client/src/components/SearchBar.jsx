import { useState } from "react";

export default function SearchBar({ onSearch }) {
  const [ticker, setTicker] = useState("");

  const handleSearch = () => {
    const symbol = ticker.trim().toUpperCase();

    // Empty or spaces only
    if (!symbol) {
      alert("Please enter a stock ticker.");
      return;
    }

    // Only letters, numbers, . and -
    if (!/^[A-Z0-9.-]{1,10}$/.test(symbol)) {
      alert("Please enter a valid ticker symbol.");
      return;
    }

    onSearch(symbol);
  };

  return (
    <div className="flex gap-3 mb-8">

      <input
        className="flex-1 p-3 rounded-lg bg-gray-800 text-white"
        placeholder="Enter stock ticker (AAPL)"
        value={ticker}
        onChange={(e) => setTicker(e.target.value.toUpperCase())}
        onKeyDown={(e) => {
          if (e.key === "Enter") {
            handleSearch();
          }
        }}
      />

      <button
        onClick={handleSearch}
        className="bg-blue-600 hover:bg-blue-700 px-6 rounded-lg text-white"
      >
        Search
      </button>

    </div>
  );
}