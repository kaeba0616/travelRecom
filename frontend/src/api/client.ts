import axios from 'axios';
import type { SurveyQuestion, SurveyAnswers, RecommendationItem } from '../types';

const api = axios.create({ baseURL: '/api' });

export async function fetchQuestions(): Promise<SurveyQuestion[]> {
  const { data } = await api.get('/survey/questions');
  return data.questions;
}

export async function submitSurvey(answers: SurveyAnswers): Promise<{
  recommendations: RecommendationItem[];
  total_candidates: number;
}> {
  const { data } = await api.post('/survey/submit', answers);
  return data;
}

// Collection API
export interface CountryInfo {
  key: string;
  name: string;
  name_ko: string;
  region: string;
  major_cities: string[];
  collected: boolean;
  collecting: boolean;
}

export async function fetchAvailableCountries(): Promise<CountryInfo[]> {
  const { data } = await api.get('/collect/available');
  return data.countries;
}

export async function startCollection(countryKey: string): Promise<void> {
  await api.post('/collect/start', { country_key: countryKey });
}

export async function checkCollectionStatus(countryKey: string): Promise<{
  status: string;
  message?: string;
}> {
  const { data } = await api.get(`/collect/status/${countryKey}`);
  return data;
}
