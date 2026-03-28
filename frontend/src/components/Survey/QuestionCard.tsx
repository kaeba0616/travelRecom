import type { SurveyQuestion, SurveyAnswers } from '../../types';

interface QuestionCardProps {
  question: SurveyQuestion;
  answers: SurveyAnswers;
  onSingleChoice: (questionId: string, value: string) => void;
  onMultiToggle: (questionId: string, value: string) => void;
  onSliderChange: (questionId: string, values: Record<string, number>) => void;
}

const FIELD_MAP: Record<string, keyof SurveyAnswers> = {
  travel_style: 'travel_styles',
  budget: 'budget',
  climate: 'climate',
  duration: 'duration',
  companions: 'companions',
  travel_month: 'travel_month',
  departure: 'departure',
  priorities: 'priorities',
};

export default function QuestionCard({
  question,
  answers,
  onSingleChoice,
  onMultiToggle,
  onSliderChange,
}: QuestionCardProps) {
  const field = FIELD_MAP[question.id];

  return (
    <div className="animate-fade-in">
      <h2 className="text-2xl font-bold text-slate-800 mb-2">{question.question}</h2>
      {question.subtitle && (
        <p className="text-slate-500 mb-6">{question.subtitle}</p>
      )}

      {question.type === 'single_choice' && question.options && (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {question.options.map(opt => {
            const selected = answers[field] === opt.value;
            return (
              <button
                key={opt.value}
                onClick={() => onSingleChoice(question.id, opt.value)}
                className={`flex items-center gap-3 p-4 rounded-xl border-2 text-left transition-all
                  ${selected
                    ? 'border-blue-500 bg-blue-50 shadow-md'
                    : 'border-slate-200 bg-white hover:border-slate-300 hover:shadow-sm'
                  }`}
              >
                <span className="text-2xl">{opt.icon}</span>
                <div>
                  <div className="font-medium text-slate-800">{opt.label}</div>
                  {opt.description && (
                    <div className="text-sm text-slate-500">{opt.description}</div>
                  )}
                </div>
              </button>
            );
          })}
        </div>
      )}

      {question.type === 'multi_choice' && question.options && (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {question.options.map(opt => {
            const selected = (answers[field] as string[]).includes(opt.value);
            return (
              <button
                key={opt.value}
                onClick={() => onMultiToggle(question.id, opt.value)}
                className={`flex items-center gap-3 p-4 rounded-xl border-2 text-left transition-all
                  ${selected
                    ? 'border-blue-500 bg-blue-50 shadow-md'
                    : 'border-slate-200 bg-white hover:border-slate-300 hover:shadow-sm'
                  }`}
              >
                <span className="text-2xl">{opt.icon}</span>
                <div className="font-medium text-slate-800">{opt.label}</div>
                {selected && (
                  <span className="ml-auto text-blue-500 text-xl">&#10003;</span>
                )}
              </button>
            );
          })}
        </div>
      )}

      {question.type === 'slider_group' && question.items && (
        <div className="space-y-6">
          {question.items.map(item => {
            const val = (answers[field] as Record<string, number>)[item.key] ?? item.default;
            return (
              <div key={item.key} className="bg-white rounded-xl p-4 border border-slate-200">
                <div className="flex items-center justify-between mb-2">
                  <span className="flex items-center gap-2">
                    <span className="text-xl">{item.icon}</span>
                    <span className="font-medium text-slate-700">{item.label}</span>
                  </span>
                  <span className="text-lg font-bold text-blue-600">{val}</span>
                </div>
                <input
                  type="range"
                  min={item.min}
                  max={item.max}
                  value={val}
                  onChange={e => {
                    const current = answers[field] as Record<string, number>;
                    onSliderChange(question.id, { ...current, [item.key]: Number(e.target.value) });
                  }}
                  className="w-full accent-blue-500"
                />
                <div className="flex justify-between text-xs text-slate-400 mt-1">
                  <span>낮음</span>
                  <span>높음</span>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
