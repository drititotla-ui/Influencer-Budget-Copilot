import type { CampaignFormValues } from "@/types/campaign";

/**
 * Temporary typed placeholders aligned with docs/api_contract.md.
 * Will be replaced by exact API types from frontend/src/types/api.ts in Issue #53.
 */
export interface CampaignAnalysisPlaceholder {
  is_synthetic: boolean;
  disclaimer?: string;
  filter_summary?: {
    total_candidates: number;
    eligible_count: number;
    removed_by_rule?: Record<string, number>;
  };
  recommendations: Array<Record<string, unknown>>;
}

export interface OptimizationPlanPlaceholder {
  is_synthetic: boolean;
  solver_status: string;
  constraints_passed: boolean;
  total_budget: number;
  total_allocated: number;
  unallocated_reserve: number;
  expected_total_return?: number;
  allocations: Array<Record<string, unknown>>;
  staged_plan?: {
    baseline_split_note?: string;
    stages: Array<Record<string, unknown>>;
  };
  disclaimer?: string;
}

export interface StagePerformanceEntryPlaceholder {
  stage: number;
  is_simulated: boolean;
  is_synthetic: boolean;
  cumulative_spent: number;
  remaining_budget: number;
  stage_decision: "advance" | "hold" | "pause" | string;
  stage_rationale?: string;
  influencer_evaluations: Array<Record<string, unknown>>;
}

export interface ReallocationRecordPlaceholder {
  is_synthetic: boolean;
  cumulative_spent: number;
  remaining_budget: number;
  reallocated_total: number;
  unallocated_reserve: number;
  constraints_passed: boolean;
  allocations: Array<Record<string, unknown>>;
  summary?: string;
  disclaimer?: string;
  recordedAt?: string;
}

export interface CampaignWorkflowState {
  brief: CampaignFormValues | null;
  analysis: CampaignAnalysisPlaceholder | null;
  optimization: OptimizationPlanPlaceholder | null;
  stagePerformance: StagePerformanceEntryPlaceholder[];
  reallocationHistory: ReallocationRecordPlaceholder[];
}
