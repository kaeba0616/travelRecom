import type { RecommendationItem } from '../../types';
import DestinationCard from './DestinationCard';

interface ResultsContainerProps {
  recommendations: RecommendationItem[];
  onReset: () => void;
}

export default function ResultsContainer({ recommendations, onReset }: ResultsContainerProps) {
  return (
    <div className="max-w-3xl mx-auto px-4 py-8">
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-slate-800 mb-2">
          맞춤 여행지 추천 결과
        </h1>
        <p className="text-slate-500">
          설문 응답을 기반으로 {recommendations.length}개의 여행지를 추천합니다
        </p>
      </div>

      <div className="space-y-6">
        {recommendations.map((item, idx) => (
          <DestinationCard key={item.destination_id} item={item} rank={idx + 1} />
        ))}
      </div>

      <div className="text-center mt-10">
        <button
          onClick={onReset}
          className="px-8 py-3 rounded-xl text-blue-600 bg-blue-50 hover:bg-blue-100 font-medium transition-colors"
        >
          다시 설문하기
        </button>
      </div>
    </div>
  );
}
