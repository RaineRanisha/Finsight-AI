import { useEffect, useState } from "react";
import api from "../api/axios";

export default function PortfolioCard() {
  const [portfolio, setPortfolio] = useState(null);

  useEffect(() => {
    const fetchPortfolio = async () => {
      try {
        const token = localStorage.getItem("token");

        const res = await api.get("/portfolio", {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });

        setPortfolio(res.data);
      } catch (err) {
       
      }
    };

    fetchPortfolio();
  }, []);

  if (!portfolio) {
    return (
      <div className="bg-gray-900 rounded-xl p-6">
        <h2 className="text-xl font-bold">
          Portfolio
        </h2>

        <p className="text-gray-400 mt-4">
          Loading...
        </p>
      </div>
    );
  }

  return (
    <div className="bg-gray-900 rounded-xl p-6">
      <h2 className="text-xl font-bold mb-4">
        Portfolio
      </h2>

      <p>
        💰 Invested:
        <br />
        ${portfolio.totalInvested}
      </p>

      <br />

      <p>
        📈 Current Value:
        <br />
        ${portfolio.totalCurrentValue}
      </p>

      <br />

      <p
        className={
          portfolio.totalPnL >= 0
            ? "text-green-400"
            : "text-red-400"
        }
      >
        P&L: ${portfolio.totalPnL}
      </p>
    </div>
  );
}