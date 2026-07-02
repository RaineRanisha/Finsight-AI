export default function SentimentCard({ data }) {
  if (!data) {
    return (
      <div className="bg-gray-900 rounded-xl p-6">
        <h2 className="text-2xl font-bold">
          Sentiment Analysis
        </h2>

        <p className="text-gray-500 mt-4">
          No sentiment data available.
        </p>
      </div>
    );
  }

  const total =
    (data.positive || 0) +
    (data.neutral || 0) +
    (data.negative || 0);

  const dominant = Math.max(
    data.positive || 0,
    data.neutral || 0,
    data.negative || 0
  );

  const confidence =
    total > 0 ? dominant / total : 0;

  let confidenceLabel = "Low";

  if (confidence >= 0.75)
    confidenceLabel = "High";
  else if (confidence >= 0.55)
    confidenceLabel = "Moderate";

  let sentimentColor = "text-yellow-400";

  if (data.label === "positive")
    sentimentColor = "text-green-400";

  if (data.label === "negative")
    sentimentColor = "text-red-400";

  const posPct = total ? data.positive / total : 0;
  const negPct = total ? data.negative / total : 0;
  const neuPct = total ? data.neutral / total : 0;

  let summary = "";

  if (posPct >= 0.55) {
    summary =
      "Recent news coverage is predominantly positive, indicating optimistic market sentiment.";
  } else if (negPct >= 0.55) {
    summary =
      "Recent news coverage is predominantly negative, reflecting cautious market sentiment.";
  } else if (neuPct >= 0.55) {
    summary =
      "Recent news coverage is largely neutral with limited directional bias.";
  } else {
    summary =
      "Recent news coverage is balanced across positive, neutral and negative articles.";
  }

  return (
    <div className="bg-gray-900 rounded-xl p-6">

      <h2 className="text-2xl font-bold mb-5">
        Sentiment Analysis
      </h2>

      <div className="mb-5">

        <h1
          className={`text-4xl font-bold capitalize ${sentimentColor}`}
        >
          {data.label}
        </h1>

      </div>

      <div className="space-y-3 text-sm">

        <div className="flex justify-between">
          <span className="text-gray-400">
            Sentiment Score
          </span>

          <span>
            {data.aggregateScore?.toFixed(2)}
          </span>
        </div>

        <div className="flex justify-between">
          <span className="text-gray-400">
            Confidence
          </span>

          <span>
            {confidenceLabel}
          </span>
        </div>

        <div className="flex justify-between">
          <span className="text-gray-400">
            News Coverage
          </span>

          <span>
            {total} Articles
          </span>
        </div>

      </div>

      <hr className="border-gray-700 my-5" />

      <div className="space-y-3">

        <div className="flex justify-between">
          <span>Positive</span>

          <span className="text-green-400">
            {data.positive} ({(posPct * 100).toFixed(0)}%)
          </span>

        </div>

        <div className="flex justify-between">
          <span>Neutral</span>

          <span className="text-yellow-400">
            {data.neutral} ({(neuPct * 100).toFixed(0)}%)
          </span>

        </div>

        <div className="flex justify-between">
          <span>Negative</span>

          <span className="text-red-400">
            {data.negative} ({(negPct * 100).toFixed(0)}%)
          </span>

        </div>

      </div>

      <hr className="border-gray-700 my-5" />

      <h3 className="font-semibold mb-2">
        Summary
      </h3>

      <p className="text-sm text-gray-300 leading-6">
        {summary}
      </p>

    </div>
  );
}