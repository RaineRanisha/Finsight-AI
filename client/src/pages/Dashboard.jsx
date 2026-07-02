import { useState } from "react";
import api from "../api/axios";
import Navbar from "../components/Navbar";
import SearchBar from "../components/SearchBar";

import PriceCard from "../components/PriceCard";
import RecommendationCard from "../components/RecommendationCard";
import SentimentCard from "../components/SentimentCard";
import IndicatorsCard from "../components/IndicatorsCard";
import NewsCard from "../components/NewsCard";

export default function Dashboard() {
const [result, setResult] = useState(null);
const [loading, setLoading] = useState(false);

const search = async (ticker) => {
  if (!ticker) return;

  try {
    setLoading(true);

    const token = localStorage.getItem("token");

    const res = await api.get(`/stock/${ticker}/full`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    setResult(res.data);

  } catch (err) {

  setResult(null);

  const message =
    err.response?.data?.message ||
    err.response?.data?.error ||
    "";

  if (
    err.response?.status === 404 ||
    message.toLowerCase().includes("invalid") ||
    message.toLowerCase().includes("not found") ||
    message.toLowerCase().includes("no data")
  ) {
    alert("Ticker not found.");
  } else {
    alert("Unable to fetch stock data. Please try again.");
  }

} finally {
    setLoading(false);
  }
};

  return (
    <div className="min-h-screen bg-gray-950 text-white">

      <Navbar />

      <div className="max-w-screen-2xl mx-auto p-8">

        <SearchBar onSearch={search} />
        {loading && (
  <p className="text-blue-400 mb-6">
    Loading...
  </p>
)}



<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">

<PriceCard data={result?.price} />



<RecommendationCard data={result?.recommendation} />

<SentimentCard data={result?.sentiment} />

<div className="lg:col-span-1">
  <IndicatorsCard data={result?.indicators} />
</div>

<div className="lg:col-span-2">
  <NewsCard data={result?.news} />
</div>


        </div>

      </div>

    </div>
  );
}