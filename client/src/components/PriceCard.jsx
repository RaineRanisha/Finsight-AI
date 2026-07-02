export default function PriceCard({ data }) {
  if (!data) {
    return (
      <div className="bg-gray-900 rounded-xl p-6">
        <h2 className="text-2xl font-bold">Price</h2>
        <p className="text-gray-500 mt-4">
          Search for a stock
        </p>
      </div>
    );
  }

  const positive = data.change >= 0;

  const formatNumber = (value) => {
    if (value == null) return "-";

    if (value >= 1e12)
      return (value / 1e12).toFixed(2) + "T";

    if (value >= 1e9)
      return (value / 1e9).toFixed(2) + "B";

    if (value >= 1e6)
      return (value / 1e6).toFixed(2) + "M";

    return value.toLocaleString();
  };

  return (
    <div className="bg-gray-900 rounded-xl p-6">

      <div className="mb-6">

        <h2 className="text-3xl font-bold">
          {data.companyName}
        </h2>

        <p className="text-gray-400 uppercase">
          {data.ticker}
        </p>

      </div>

      <h1 className="text-5xl font-bold">
        ${data.currentPrice?.toFixed(2)}
      </h1>

      <p
        className={`mt-2 text-lg font-semibold ${
          positive ? "text-green-400" : "text-red-400"
        }`}
      >
        {positive ? "+" : ""}
        {data.change} ({data.percentChange}%)
      </p>

      <hr className="my-5 border-gray-700" />

      <div className="space-y-3 text-sm">

        <div className="flex justify-between">
          <span className="text-gray-400">Open</span>
          <span>${data.open?.toFixed(2)}</span>
        </div>

        <div className="flex justify-between">
          <span className="text-gray-400">
            Previous Close
          </span>
          <span>${data.previousClose?.toFixed(2)}</span>
        </div>

        <div className="flex justify-between">
          <span className="text-gray-400">Day High</span>
          <span>${data.high?.toFixed(2)}</span>
        </div>

        <div className="flex justify-between">
          <span className="text-gray-400">Day Low</span>
          <span>${data.low?.toFixed(2)}</span>
        </div>

        <div className="flex justify-between">
          <span className="text-gray-400">
            52W High
          </span>
          <span>
            {data.week52High
              ? `$${data.week52High.toFixed(2)}`
              : "-"}
          </span>
        </div>

        <div className="flex justify-between">
          <span className="text-gray-400">
            52W Low
          </span>
          <span>
            {data.week52Low
              ? `$${data.week52Low.toFixed(2)}`
              : "-"}
          </span>
        </div>

        <div className="flex justify-between">
          <span className="text-gray-400">
            Market Cap
          </span>
          <span>
            {formatNumber(data.marketCap)}
          </span>
        </div>

        <div className="flex justify-between">
          <span className="text-gray-400">
            Avg Volume
          </span>
          <span>
            {formatNumber(data.volume)}
          </span>
        </div>

        <div className="flex justify-between">
          <span className="text-gray-400">
            P/E Ratio
          </span>
          <span>
            {data.peRatio
              ? data.peRatio.toFixed(2)
              : "-"}
          </span>
        </div>

        <div className="flex justify-between">
          <span className="text-gray-400">
            Beta
          </span>
          <span>
            {data.beta
              ? data.beta.toFixed(2)
              : "-"}
          </span>
        </div>

      </div>

    </div>
  );
}