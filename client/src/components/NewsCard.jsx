export default function NewsCard({ data }) {
  if (!data || !Array.isArray(data) || data.length === 0) {
    return (
      <div className="bg-gray-900 rounded-xl p-6">
        <h2 className="text-2xl font-bold">
          Latest News
        </h2>

        <p className="text-gray-400 mt-4">
          No news available.
        </p>
      </div>
    );
  }

  return (
    <div className="bg-gray-900 rounded-xl p-6 h-full">

      <h2 className="text-2xl font-bold mb-6">
        Latest News ({data.length})
      </h2>

      <div className="space-y-5">

        {data.slice(0, 5).map((article, index) => (

          <div
            key={index}
            className={
              index !== Math.min(data.length, 8) - 1
                ? "border-b border-gray-700 pb-4"
                : ""
            }
          >

            <a
              href={article.url}
              target="_blank"
              rel="noreferrer"
              className="font-semibold text-blue-400 hover:text-blue-300 leading-6"
            >
              {article.title}
            </a>

            <div className="text-xs text-gray-500 mt-2">

              {article.source}

              {article.publishedAt && (
                <>
                  {" • "}
                  {new Date(article.publishedAt).toLocaleDateString()}
                </>
              )}

            </div>

          </div>

        ))}

      </div>

    </div>
  );
}