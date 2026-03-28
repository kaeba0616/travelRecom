export interface SurveyOption {
  value: string;
  label: string;
  icon: string;
  description?: string;
}

export interface SliderItem {
  key: string;
  label: string;
  icon: string;
  min: number;
  max: number;
  default: number;
}

export interface SurveyQuestion {
  id: string;
  question: string;
  subtitle?: string;
  type: 'single_choice' | 'multi_choice' | 'slider_group';
  options?: SurveyOption[];
  items?: SliderItem[];
  min_select?: number;
  max_select?: number;
}

export interface SurveyAnswers {
  travel_styles: string[];
  budget: string;
  climate: string;
  duration: string;
  companions: string;
  travel_month: string;
  departure: string;
  priorities: Record<string, number>;
}

export interface ScoreBreakdown {
  style: number;
  budget: number;
  climate: number;
  season: number;
  companion: number;
  accessibility: number;
  quality: number;
}

export interface AccommodationInfo {
  name: string;
  type: string | null;
  rating: number | null;
  price_per_night_usd: number | null;
  price_tier: string | null;
}

export interface AttractionInfo {
  name: string;
  category: string | null;
  rating: number | null;
  description: string | null;
}

export interface RecommendationItem {
  destination_id: number;
  name: string;
  name_ko: string;
  region: string;
  major_cities: string[];
  match_score: number;
  score_breakdown: ScoreBreakdown;
  budget_tier: string | null;
  avg_daily_budget_usd: number | null;
  climate_type: string | null;
  safety_score: number | null;
  image_url: string | null;
  tags: string[];
  flight_hours: number | null;
  flight_price_usd: number | null;
  top_accommodations: AccommodationInfo[];
  top_attractions: AttractionInfo[];
}
