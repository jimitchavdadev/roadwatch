export type UserRole = 'CITIZEN' | 'INSPECTOR' | 'DISPATCHER' | 'CONTRACTOR' | 'ADMIN';

export interface AuthUser {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  company_name?: string | null;
}

export interface RoadReport {
  id: string;
  code: string;
  title: string;
  description: string;
  road_name: string;
  road_class: string;
  latitude: number;
  longitude: number;
  media_type: string;
  media_url?: string | null;
  annotated_url?: string | null;
  defect_type: string;
  severity_score: number;
  confidence: number;
  detected_count: number;
  status: string;
  created_at: string;
}

export interface HeatmapCell {
  lat: number;
  lng: number;
  defect_count: number;
  avg_severity: number;
  max_severity: number;
}

export interface WorkOrder {
  id: string;
  report_id: string;
  report_code?: string | null;
  report_title?: string | null;
  contractor_id: string;
  contractor_name?: string | null;
  status: string;
  instructions: string;
  before_url?: string | null;
  after_url?: string | null;
  repair_notes?: string | null;
  quality_delta_score?: number | null;
  verified_passed?: boolean | null;
  assigned_at: string;
}

export interface ContractorMetric {
  contractor_id: string;
  contractor_name: string;
  total_assigned: number;
  active_jobs: number;
  completed_jobs: number;
  verification_pass_rate: number;
  avg_turnaround_hours: number;
  avg_surface_improvement: number;
}

export interface ContractorAnalytics {
  total_reports: number;
  avg_severity: number;
  verified_repairs: number;
  contractors: ContractorMetric[];
}
