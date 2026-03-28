import type { RecommendationItem } from '../../types';

interface DestinationCardProps {
  item: RecommendationItem;
  rank: number;
}

const SCORE_LABELS: Record<string, string> = {
  style: '스타일',
  budget: '예산',
  climate: '기후',
  season: '시즌',
  companion: '동행',
  accessibility: '접근성',
  quality: '품질',
};

const BUDGET_LABELS: Record<string, string> = {
  budget: '저예산',
  moderate: '보통',
  luxury: '럭셔리',
};

export default function DestinationCard({ item, rank }: DestinationCardProps) {
  const breakdown = item.score_breakdown;
  const scoreEntries = Object.entries(breakdown) as [string, number][];

  return (
    <div className="bg-white rounded-2xl border border-slate-200 overflow-hidden shadow-sm hover:shadow-lg transition-shadow">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-500 to-cyan-500 p-5 text-white">
        <div className="flex items-start justify-between">
          <div>
            <div className="text-sm font-medium opacity-80">#{rank} 추천</div>
            <h3 className="text-2xl font-bold mt-1">{item.name_ko}</h3>
            <p className="text-sm opacity-90">{item.name} · {item.region}</p>
            {item.major_cities.length > 0 && (
              <p className="text-xs opacity-80 mt-1">
                주요 도시: {item.major_cities.join(', ')}
              </p>
            )}
          </div>
          <div className="text-right">
            <div className="text-3xl font-bold">{Math.round(item.match_score)}</div>
            <div className="text-xs opacity-80">매칭 점수</div>
          </div>
        </div>
      </div>

      <div className="p-5">
        {/* Key info */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-5">
          {item.flight_hours && (
            <div className="text-center p-2 bg-slate-50 rounded-lg">
              <div className="text-lg font-bold text-slate-700">{item.flight_hours}h</div>
              <div className="text-xs text-slate-500">비행시간</div>
            </div>
          )}
          {item.flight_price_usd && (
            <div className="text-center p-2 bg-slate-50 rounded-lg">
              <div className="text-lg font-bold text-slate-700">${item.flight_price_usd}</div>
              <div className="text-xs text-slate-500">항공 평균</div>
            </div>
          )}
          {item.avg_daily_budget_usd && (
            <div className="text-center p-2 bg-slate-50 rounded-lg">
              <div className="text-lg font-bold text-slate-700">${item.avg_daily_budget_usd}</div>
              <div className="text-xs text-slate-500">1일 비용</div>
            </div>
          )}
          {item.budget_tier && (
            <div className="text-center p-2 bg-slate-50 rounded-lg">
              <div className="text-lg font-bold text-slate-700">
                {BUDGET_LABELS[item.budget_tier] || item.budget_tier}
              </div>
              <div className="text-xs text-slate-500">예산 등급</div>
            </div>
          )}
        </div>

        {/* Score breakdown bars */}
        <div className="mb-5">
          <h4 className="text-sm font-medium text-slate-600 mb-3">매칭 분석</h4>
          <div className="space-y-2">
            {scoreEntries.map(([key, val]) => (
              <div key={key} className="flex items-center gap-2">
                <span className="text-xs text-slate-500 w-14 text-right">
                  {SCORE_LABELS[key] || key}
                </span>
                <div className="flex-1 h-3 bg-slate-100 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-gradient-to-r from-blue-400 to-cyan-400 rounded-full transition-all duration-700"
                    style={{ width: `${Math.round(val * 100)}%` }}
                  />
                </div>
                <span className="text-xs text-slate-600 w-10">
                  {Math.round(val * 100)}%
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Top attractions */}
        {item.top_attractions.length > 0 && (
          <div className="mb-4">
            <h4 className="text-sm font-medium text-slate-600 mb-2">주요 관광지</h4>
            <div className="flex flex-wrap gap-2">
              {item.top_attractions.map((a, i) => (
                <span key={i} className="inline-flex items-center gap-1 px-3 py-1 bg-blue-50 text-blue-700 text-sm rounded-full">
                  {a.name}
                  {a.rating && <span className="text-blue-400">({a.rating})</span>}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Top accommodations */}
        {item.top_accommodations.length > 0 && (
          <div>
            <h4 className="text-sm font-medium text-slate-600 mb-2">추천 숙소</h4>
            <div className="space-y-1">
              {item.top_accommodations.map((a, i) => (
                <div key={i} className="flex justify-between items-center text-sm">
                  <span className="text-slate-700">{a.name}</span>
                  <span className="text-slate-500">
                    {a.price_per_night_usd && `$${a.price_per_night_usd}/박`}
                    {a.rating && ` · ${a.rating}점`}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
