export interface User {
  id: string;
  email: string;
  full_name: string;
  phone: string;
  profile_photo: string | null;
  preferred_location: string;
  region: string;
  latitude: number | null;
  longitude: number | null;
  farming_experience_years: number;
  primary_crops: string[];
  bio: string;
  is_active: boolean;
  is_email_verified: boolean;
  two_factor_enabled: boolean;
  roles: string[];
  permissions: string[];
  created_at: string;
  last_login: string | null;
}

export interface Farm {
  id: string;
  owner: string;
  owner_email: string;
  owner_name: string;
  name: string;
  location_name: string;
  region: string;
  country: string;
  total_area: string | number;
  area_unit: "acres" | "hectares" | "sq_meters";
  water_availability: string;
  description: string;
  fields: Field[];
  fields_count: number;
  created_at: string;
}

export interface Field {
  id: string;
  farm: string;
  farm_name: string;
  name: string;
  area: string | number;
  area_unit: string;
  soil_type: string;
  irrigation_method: string;
  ph_level: string | number | null;
  notes: string;
  crop_cycles_count: number;
}

export interface Crop {
  id: string;
  name: string;
  scientific_name: string;
  category: string;
  typical_duration_days: number;
}

export interface CropCycle {
  id: string;
  field: string;
  field_name: string;
  farm_name: string;
  crop: string;
  crop_name: string;
  sowing_date: string;
  expected_harvest_date: string;
  growth_stage: string;
  status: string;
  expected_yield_kg: string | null;
}

export interface DiseasePrediction {
  id: string;
  user_email: string;
  crop_name: string;
  predicted_label: string;
  disease_name: string;
  is_healthy: boolean;
  is_uncertain: boolean;
  confidence_score: number;
  severity: string;
  status: string;
  review_status: string;
  top_predictions: { label: string; disease_name: string; confidence: number }[];
  diagnostics: Record<string, number>;
  model_metadata_snapshot: { model_name?: string; model_version?: string };
  disclaimer: string;
  crop_image: { id: string; image: string; original_filename: string };
  expert_reviews: {
    id: string;
    expert_name: string;
    is_ai_correct: boolean;
    confirmed_disease_name: string;
    confirmed_severity: string;
    notes: string;
    created_at: string;
  }[];
  created_at: string;
}

export interface PreventiveRecommendation {
  id: string;
  crop_name: string;
  disease_name: string;
  growth_stage: string;
  region: string;
  summary: string;
  preventive_actions: string[];
  cultural_practices: string;
  biological_controls: string;
  ipm_guidance: string;
  safety_precautions: string;
  source_type: "ai_generated" | "expert_verified";
  approval_status: "pending_approval" | "approved" | "rejected";
  approved_by_name: string;
  approval_notes: string;
  created_at: string;
}

export interface WeatherCurrent {
  location_name: string;
  temperature_c: number;
  humidity_pct: number;
  rainfall_mm: number;
  rainfall_probability_pct: number;
  wind_speed_kmh: number;
  condition: string;
  provider: string;
  is_live_api: boolean;
  is_stale: boolean;
  api_status: string;
  fetched_at: string;
}

export interface YieldPrediction {
  id: string;
  crop_name: string;
  predicted_yield_kg_per_hectare: number;
  expected_total_production_kg: number;
  uncertainty_low_kg_ha: number;
  uncertainty_high_kg_ha: number;
  historical_comparison_pct: number;
  influencing_factors: { feature: string; importance: number }[];
  model_name: string;
  model_version: string;
  model_metrics: Record<string, number>;
  disclaimer: string;
  created_at: string;
}

export interface NotificationItem {
  id: string;
  title: string;
  message: string;
  category: string;
  is_read: boolean;
  created_at: string;
}

export interface AuditLogItem {
  id: string;
  actor_email: string;
  action: string;
  resource_type: string;
  resource_id: string;
  severity: "info" | "warning" | "critical";
  ip_address: string | null;
  details: Record<string, unknown>;
  created_at: string;
}
