export default function IndicatorsCard({ data }) {
  if (!data) {
    return (
      <div className="bg-gray-900 rounded-xl p-6">
        Technical Indicators
      </div>
    );
  }

  const rsiColor =
    data.rsi < 30
      ? "text-green-400"
      : data.rsi > 70
      ? "text-red-400"
      : "text-yellow-400";

  const trendColor =
    data.trend === "bullish"
      ? "text-green-400"
      : data.trend === "bearish"
      ? "text-red-400"
      : "text-yellow-400";

  return (
    <div className="bg-gray-900 rounded-xl p-6">

      <h2 className="text-2xl font-bold mb-5">
        Technical Indicators
      </h2>

      <div className="space-y-3 text-sm">

        <div className="flex justify-between">
          <span>RSI</span>
          <span className={rsiColor}>{data.rsi.toFixed(1)}</span>
        </div>

        <div className="flex justify-between">
          <span>ADX</span>
          <span>{data.adx.toFixed(1)}</span>
        </div>

        <div className="flex justify-between">
          <span>ATR</span>
          <span>{data.atr.toFixed(2)}</span>
        </div>

        <div className="flex justify-between">
          <span>Stochastic</span>
          <span>{data.stoch.toFixed(1)}</span>
        </div>

        <div className="flex justify-between">
          <span>MACD</span>
          <span>{data.macd.macd_line.toFixed(2)}</span>
        </div>

        <div className="flex justify-between">
          <span>Signal</span>
          <span>{data.macd.signal_line.toFixed(2)}</span>
        </div>

        <div className="flex justify-between">
          <span>Histogram</span>
          <span>{data.macd.histogram.toFixed(2)}</span>
        </div>

        <div className="flex justify-between">
          <span>SMA20</span>
          <span>{data.sma20.toFixed(2)}</span>
        </div>

        <div className="flex justify-between">
          <span>SMA50</span>
          <span>{data.sma50.toFixed(2)}</span>
        </div>

        <div className="flex justify-between">
          <span>EMA20</span>
          <span>{data.ema20.toFixed(2)}</span>
        </div>

        <div className="flex justify-between">
          <span>20D Volatility</span>
          <span>{(data.volatility20 * 100).toFixed(2)}%</span>
        </div>

        <div className="flex justify-between">
          <span>Volume Ratio</span>
          <span>{data.volumeRatio.toFixed(2)}x</span>
        </div>

        <div className="flex justify-between">
          <span>Trend</span>
          <span className={trendColor}>
            {data.trend}
          </span>
        </div>

      </div>

    </div>
  );
}