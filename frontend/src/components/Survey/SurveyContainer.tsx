import { useSurvey } from '../../hooks/useSurvey';
import ProgressBar from './ProgressBar';
import QuestionCard from './QuestionCard';
import ResultsContainer from '../Results/ResultsContainer';

export default function SurveyContainer() {
  const {
    questions,
    currentStep,
    totalSteps,
    answers,
    results,
    loading,
    error,
    setAnswer,
    toggleMultiChoice,
    canProceed,
    next,
    prev,
    reset,
  } = useSurvey();

  // Show results
  if (results) {
    return <ResultsContainer recommendations={results} onReset={reset} />;
  }

  // Loading state
  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh]">
        <div className="w-16 h-16 border-4 border-blue-200 border-t-blue-500 rounded-full animate-spin mb-4" />
        <p className="text-lg text-slate-600">맞춤 여행지를 찾고 있습니다...</p>
      </div>
    );
  }

  // No questions loaded yet
  if (questions.length === 0) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <p className="text-slate-500">{error || '설문을 불러오는 중...'}</p>
      </div>
    );
  }

  const currentQuestion = questions[currentStep];
  const isLast = currentStep === totalSteps - 1;

  return (
    <div className="max-w-2xl mx-auto px-4 py-8">
      <ProgressBar current={currentStep} total={totalSteps} />

      <QuestionCard
        key={currentQuestion.id}
        question={currentQuestion}
        answers={answers}
        onSingleChoice={setAnswer}
        onMultiToggle={toggleMultiChoice}
        onSliderChange={setAnswer}
      />

      {error && (
        <p className="text-red-500 text-center mt-4">{error}</p>
      )}

      <div className="flex justify-between mt-8">
        <button
          onClick={prev}
          disabled={currentStep === 0}
          className="px-6 py-3 rounded-xl text-slate-600 bg-slate-100 hover:bg-slate-200
                     disabled:opacity-30 disabled:cursor-not-allowed transition-colors"
        >
          이전
        </button>
        <button
          onClick={next}
          disabled={!canProceed()}
          className="px-8 py-3 rounded-xl text-white bg-blue-500 hover:bg-blue-600
                     disabled:opacity-30 disabled:cursor-not-allowed transition-colors font-medium"
        >
          {isLast ? '결과 보기' : '다음'}
        </button>
      </div>
    </div>
  );
}
