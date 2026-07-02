export default function RecommendationCard({ data }) {
  if (!data) {
    return (
      <div className="bg-gray-900 rounded-xl p-6">
        Recommendation
      </div>
    );
  }

  const color =
    data.recommendation === "BUY"
      ? "text-green-400"
      : data.recommendation === "HOLD"
      ? "text-yellow-400"
      : "text-red-400";

  const buy = data.buyProbability ?? 0;
  const hold = data.holdProbability ?? 0;
  const sell = data.sellProbability ?? 0;

  const outlookColor =
    data.marketOutlook?.includes("Bull")
      ? "text-green-400"
      : data.marketOutlook?.includes("Bear")
      ? "text-red-400"
      : "text-yellow-400";

  return (
    <div className="bg-gray-900 rounded-xl p-6">

      <h2 className="text-2xl font-bold mb-4">
        Recommendation
      </h2>

      <h1 className={`text-5xl font-extrabold ${color}`}>
        {data.recommendation}
      </h1>

      <div className="mt-5 space-y-3">

        <div className="flex justify-between">
          <span className="text-gray-400">
            Model Confidence
          </span>

          <span className="font-semibold">
            {data.confidence.toFixed(1)}%
          </span>
        </div>

        <div className="flex justify-between">
          <span className="text-gray-400">
            Market Outlook
          </span>

          <span className={`font-semibold ${outlookColor}`}>
            {data.marketOutlook}
          </span>
        </div>

      </div>

      <hr className="my-5 border-gray-700" />

      <h3 className="font-semibold mb-3">
        Class Probabilities
      </h3>

      <div className="space-y-3">

        <div>

          <div className="flex justify-between text-sm mb-1">
            <span>BUY</span>
            <span>{buy.toFixed(1)}%</span>
          </div>

          <div className="w-full bg-gray-700 rounded-full h-2">

            <div
              className="bg-green-500 h-2 rounded-full"
              style={{ width: `${buy}%` }}
            />

          </div>

        </div>

        <div>

          <div className="flex justify-between text-sm mb-1">
            <span>HOLD</span>
            <span>{hold.toFixed(1)}%</span>
          </div>

          <div className="w-full bg-gray-700 rounded-full h-2">

            <div
              className="bg-yellow-400 h-2 rounded-full"
              style={{ width: `${hold}%` }}
            />

          </div>

        </div>

        <div>

          <div className="flex justify-between text-sm mb-1">
            <span>SELL</span>
            <span>{sell.toFixed(1)}%</span>
          </div>

          <div className="w-full bg-gray-700 rounded-full h-2">

            <div
              className="bg-red-500 h-2 rounded-full"
              style={{ width: `${sell}%` }}
            />

          </div>

        </div>

      </div>

      <hr className="my-5 border-gray-700" />

      <h3 className="font-semibold mb-3">
        Technical Summary
      </h3>

      <ul className="space-y-2 text-sm text-gray-300">

        {(data.technicalSummary || []).map((item, index) => (
          <li key={index}>
            • {item}
          </li>
        ))}

        {(!data.technicalSummary ||
          data.technicalSummary.length === 0) && (
          <li className="text-gray-500 italic">
            Technical summary unavailable.
          </li>
        )}

      </ul>

    </div>
  );
}