export type TripStatus = "draft" | "planned" | "ongoing" | "completed" | "cancelled";
export type Role = "owner" | "editor" | "viewer";
export type ActivityCategory =
  | "culture"
  | "nature"
  | "gastronomy"
  | "sport"
  | "shopping"
  | "nightlife"
  | "transport"
  | "other";

export interface PublicUser {
  id: number;
  username: string;
  first_name: string;
  last_name: string;
}

export interface User extends PublicUser {
  email: string;
  bio: string;
  date_joined: string;
}

export interface Participation {
  id: number;
  trip: number;
  user: PublicUser;
  role: Role;
  role_label: string;
  joined_at: string;
}

export interface Trip {
  id: number;
  title: string;
  description: string;
  start_date: string;
  end_date: string;
  duration_days: number;
  status: TripStatus;
  status_label: string;
  budget: string | null;
  owner: PublicUser;
  my_role: Role | null;
  destinations_count: number;
  activities_count: number;
  total_cost: string;
  cover_image_url: string;
  created_at: string;
  updated_at: string;
}

export interface TripDetail extends Trip {
  participations: Participation[];
}

export interface Paginated<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface TripStats {
  trips: number;
  owned: number;
  by_status: Partial<Record<TripStatus, number>>;
  destinations: number;
  activities: number;
  total_cost: string | number;
  top_countries: { country: string; visits: number }[];
}

export interface TripSummary {
  trip: number;
  title: string;
  duration_days: number;
  budget: string | null;
  total_cost: string | number;
  remaining_budget: string | number | null;
  over_budget: boolean;
  participants: number;
  by_category: { category: ActivityCategory; label: string; count: number; cost: string | number }[];
}

export interface Activity {
  id: string;
  name: string;
  description: string;
  category: ActivityCategory;
  categoryLabel: string;
  date: string;
  startTime: string | null;
  cost: string;
}

export interface Destination {
  id: string;
  city: string;
  country: string;
  countryCode: string;
  arrivalDate: string;
  departureDate: string;
  notes: string;
  imageUrl: string;
  activitiesCount: number;
  totalCost: string;
  activities: Activity[];
}

export interface DestinationWithTrip extends Destination {
  trip: {
    id: string;
    title: string;
    startDate: string;
    endDate: string;
    myRole: Role | null;
  };
}

export interface CurrentWeather {
  time: string;
  temperature: number | null;
  feels_like: number | null;
  humidity: number | null;
  precipitation: number | null;
  wind_speed: number | null;
  conditions: string;
}

export interface DailyWeather {
  date: string;
  conditions: string;
  temperature_max: number | null;
  temperature_min: number | null;
  precipitation: number | null;
  precipitation_probability: number | null;
  wind_speed_max: number | null;
}

export interface Weather {
  timezone: string;
  period: "sejour" | "prochains_jours";
  note: string | null;
  current: CurrentWeather | null;
  daily: DailyWeather[];
}

export interface CountryInfo {
  code: string;
  name: string;
  native_name: string | null;
  capital: string | null;
  emoji: string | null;
  phone_prefix: string | null;
  continent: { code?: string; name?: string };
  currency: string | null;
  currencies: string[];
  languages: { code: string; name: string; native?: string }[];
}

export interface DestinationDetails {
  location: { latitude: number; longitude: number; timezone?: string } | null;
  weather: Weather | null;
  country: CountryInfo | null;
  summary: {
    city: string;
    country: string;
    flag: string | null;
    capital: string | null;
    continent: string | null;
    currency: string | null;
    languages: string[];
    timezone: string | null;
    current_temperature: number | null;
    current_conditions: string | null;
    stay_days: number;
  };
  sources: Record<string, string>;
  errors: Record<string, string>;
}

export type FieldErrors = Record<string, string[]>;

export interface FormState {
  ok: boolean;
  message?: string;
  fieldErrors?: FieldErrors;
}

export const STATUS_OPTIONS: { value: TripStatus; label: string }[] = [
  { value: "draft", label: "Brouillon" },
  { value: "planned", label: "Planifié" },
  { value: "ongoing", label: "En cours" },
  { value: "completed", label: "Terminé" },
  { value: "cancelled", label: "Annulé" },
];

export const CATEGORY_OPTIONS: { value: ActivityCategory; label: string }[] = [
  { value: "culture", label: "Culture" },
  { value: "nature", label: "Nature" },
  { value: "gastronomy", label: "Gastronomie" },
  { value: "sport", label: "Sport" },
  { value: "shopping", label: "Magasinage" },
  { value: "nightlife", label: "Vie nocturne" },
  { value: "transport", label: "Transport" },
  { value: "other", label: "Autre" },
];
