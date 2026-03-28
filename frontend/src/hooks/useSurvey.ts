import { useState, useEffect, useCallback } from 'react';
import type { SurveyQuestion, SurveyAnswers, RecommendationItem } from '../types';
import { fetchQuestions, submitSurvey } from '../api/client';

const INITIAL_ANSWERS: SurveyAnswers = {
  travel_styles: [],
  budget: '',
  climate: '',
  duration: '',
  companions: '',
  travel_month: '',
  departure: '',
  priorities: { value: 3, safety: 3, food_quality: 3, sightseeing: 3, accessibility: 3 },
};

// Map question id to the answer field name
const QUESTION_FIELD_MAP: Record<string, keyof SurveyAnswers> = {
  travel_style: 'travel_styles',
  budget: 'budget',
  climate: 'climate',
  duration: 'duration',
  companions: 'companions',
  travel_month: 'travel_month',
  departure: 'departure',
  priorities: 'priorities',
};

export function useSurvey() {
  const [questions, setQuestions] = useState<SurveyQuestion[]>([]);
  const [currentStep, setCurrentStep] = useState(0);
  const [answers, setAnswers] = useState<SurveyAnswers>(INITIAL_ANSWERS);
  const [results, setResults] = useState<RecommendationItem[] | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchQuestions()
      .then(setQuestions)
      .catch(() => setError('설문을 불러오지 못했습니다.'));
  }, []);

  const setAnswer = useCallback((questionId: string, value: string | string[] | Record<string, number>) => {
    const field = QUESTION_FIELD_MAP[questionId];
    if (!field) return;
    setAnswers(prev => ({ ...prev, [field]: value }));
  }, []);

  const toggleMultiChoice = useCallback((questionId: string, value: string) => {
    const field = QUESTION_FIELD_MAP[questionId] as 'travel_styles';
    setAnswers(prev => {
      const current = prev[field] as string[];
      const next = current.includes(value)
        ? current.filter(v => v !== value)
        : [...current, value];
      return { ...prev, [field]: next };
    });
  }, []);

  const canProceed = useCallback(() => {
    if (!questions[currentStep]) return false;
    const q = questions[currentStep];
    const field = QUESTION_FIELD_MAP[q.id];
    if (!field) return false;

    const val = answers[field];
    if (q.type === 'multi_choice') {
      return Array.isArray(val) && val.length >= (q.min_select || 1);
    }
    if (q.type === 'slider_group') {
      return true; // sliders always have defaults
    }
    return val !== '' && val !== undefined;
  }, [questions, currentStep, answers]);

  const next = useCallback(async () => {
    if (currentStep < questions.length - 1) {
      setCurrentStep(s => s + 1);
    } else {
      // Submit
      setLoading(true);
      setError(null);
      try {
        const data = await submitSurvey(answers);
        setResults(data.recommendations);
      } catch {
        setError('추천 결과를 가져오지 못했습니다.');
      } finally {
        setLoading(false);
      }
    }
  }, [currentStep, questions.length, answers]);

  const prev = useCallback(() => {
    if (currentStep > 0) setCurrentStep(s => s - 1);
  }, [currentStep]);

  const reset = useCallback(() => {
    setCurrentStep(0);
    setAnswers(INITIAL_ANSWERS);
    setResults(null);
    setError(null);
  }, []);

  return {
    questions,
    currentStep,
    totalSteps: questions.length,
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
  };
}
