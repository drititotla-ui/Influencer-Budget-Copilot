import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useReducer,
  type ReactNode,
} from "react";
import type { CampaignFormValues } from "@/types/campaign";
import type {
  CampaignAnalysisPlaceholder,
  CampaignWorkflowState,
  OptimizationPlanPlaceholder,
  ReallocationRecordPlaceholder,
  StagePerformanceEntryPlaceholder,
} from "@/types/workflow";

export const CAMPAIGN_STORAGE_KEY = "ibc_campaign_workflow_v1";
export const CAMPAIGN_STORAGE_VERSION = 1;

export const INITIAL_CAMPAIGN_STATE: CampaignWorkflowState = {
  brief: null,
  analysis: null,
  optimization: null,
  stagePerformance: [],
  reallocationHistory: [],
};

interface PersistedEnvelope {
  version: number;
  state: CampaignWorkflowState;
}

export type CampaignAction =
  | { type: "UPDATE_BRIEF"; payload: CampaignFormValues }
  | { type: "SAVE_ANALYSIS"; payload: CampaignAnalysisPlaceholder }
  | { type: "SAVE_OPTIMIZATION"; payload: OptimizationPlanPlaceholder }
  | { type: "RECORD_PERFORMANCE"; payload: StagePerformanceEntryPlaceholder }
  | { type: "RECORD_REALLOCATION"; payload: ReallocationRecordPlaceholder }
  | { type: "RESET_CAMPAIGN" };

function isPlainObject(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function isFiniteNumber(value: unknown): value is number {
  return typeof value === "number" && Number.isFinite(value);
}

function isValidStagePerformanceEntry(
  value: unknown
): value is StagePerformanceEntryPlaceholder {
  if (!isPlainObject(value)) {
    return false;
  }
  return (
    isFiniteNumber(value.stage) &&
    typeof value.is_simulated === "boolean" &&
    typeof value.is_synthetic === "boolean" &&
    isFiniteNumber(value.cumulative_spent) &&
    isFiniteNumber(value.remaining_budget) &&
    typeof value.stage_decision === "string" &&
    (value.stage_rationale === undefined ||
      typeof value.stage_rationale === "string") &&
    Array.isArray(value.influencer_evaluations) &&
    value.influencer_evaluations.every(isPlainObject)
  );
}

function isValidReallocationRecord(
  value: unknown
): value is ReallocationRecordPlaceholder {
  if (!isPlainObject(value)) {
    return false;
  }
  return (
    typeof value.is_synthetic === "boolean" &&
    isFiniteNumber(value.cumulative_spent) &&
    isFiniteNumber(value.remaining_budget) &&
    isFiniteNumber(value.reallocated_total) &&
    isFiniteNumber(value.unallocated_reserve) &&
    typeof value.constraints_passed === "boolean" &&
    Array.isArray(value.allocations) &&
    value.allocations.every(isPlainObject) &&
    (value.summary === undefined || typeof value.summary === "string") &&
    (value.disclaimer === undefined || typeof value.disclaimer === "string") &&
    (value.recordedAt === undefined || typeof value.recordedAt === "string")
  );
}

function isValidBrief(value: unknown): value is CampaignFormValues {
  if (!isPlainObject(value)) {
    return false;
  }
  return (
    typeof value.campaignName === "string" &&
    typeof value.campaignCategory === "string" &&
    typeof value.objective === "string" &&
    typeof value.totalBudgetInr === "string" &&
    typeof value.audienceAgeMin === "string" &&
    typeof value.audienceAgeMax === "string" &&
    typeof value.audienceLocation === "string" &&
    typeof value.preferredPlatform === "string" &&
    Array.isArray(value.creatorCategories) &&
    value.creatorCategories.every((item) => typeof item === "string") &&
    typeof value.durationWeeks === "string"
  );
}

function isValidPersistedState(value: unknown): value is CampaignWorkflowState {
  if (!isPlainObject(value)) {
    return false;
  }
  const briefValid = value.brief === null || isValidBrief(value.brief);
  const analysisValid = value.analysis === null || isPlainObject(value.analysis);
  const optimizationValid =
    value.optimization === null || isPlainObject(value.optimization);
  const performanceValid =
    Array.isArray(value.stagePerformance) &&
    value.stagePerformance.every(isValidStagePerformanceEntry);
  const reallocationValid =
    Array.isArray(value.reallocationHistory) &&
    value.reallocationHistory.every(isValidReallocationRecord);

  return (
    briefValid &&
    analysisValid &&
    optimizationValid &&
    performanceValid &&
    reallocationValid
  );
}

export function areBriefsEqual(
  a: CampaignFormValues | null,
  b: CampaignFormValues | null
): boolean {
  if (a === b) {
    return true;
  }
  if (!a || !b) {
    return false;
  }
  if (
    a.campaignName !== b.campaignName ||
    a.campaignCategory !== b.campaignCategory ||
    a.objective !== b.objective ||
    a.totalBudgetInr !== b.totalBudgetInr ||
    a.audienceAgeMin !== b.audienceAgeMin ||
    a.audienceAgeMax !== b.audienceAgeMax ||
    a.audienceLocation !== b.audienceLocation ||
    a.preferredPlatform !== b.preferredPlatform ||
    a.durationWeeks !== b.durationWeeks ||
    a.creatorCategories.length !== b.creatorCategories.length
  ) {
    return false;
  }
  return a.creatorCategories.every(
    (category, index) => category === b.creatorCategories[index]
  );
}

function isInitialCampaignState(state: CampaignWorkflowState): boolean {
  return (
    state.brief === null &&
    state.analysis === null &&
    state.optimization === null &&
    state.stagePerformance.length === 0 &&
    state.reallocationHistory.length === 0
  );
}

function getSafeStorage(explicitStorage?: Storage | null): Storage | null {
  if (explicitStorage !== undefined) {
    return explicitStorage;
  }
  if (typeof window === "undefined") {
    return null;
  }
  try {
    return window.localStorage;
  } catch {
    return null;
  }
}

export function loadInitialCampaignState(
  explicitStorage?: Storage | null
): CampaignWorkflowState {
  const storage = getSafeStorage(explicitStorage);
  if (!storage) {
    return INITIAL_CAMPAIGN_STATE;
  }

  try {
    const raw = storage.getItem(CAMPAIGN_STORAGE_KEY);
    if (!raw) {
      return INITIAL_CAMPAIGN_STATE;
    }
    const parsed: unknown = JSON.parse(raw);
    if (
      !isPlainObject(parsed) ||
      parsed.version !== CAMPAIGN_STORAGE_VERSION ||
      !isValidPersistedState(parsed.state)
    ) {
      return INITIAL_CAMPAIGN_STATE;
    }
    return parsed.state;
  } catch {
    return INITIAL_CAMPAIGN_STATE;
  }
}

export function persistCampaignState(
  state: CampaignWorkflowState,
  explicitStorage?: Storage | null
): void {
  const storage = getSafeStorage(explicitStorage);
  if (!storage) {
    return;
  }

  try {
    if (isInitialCampaignState(state)) {
      storage.removeItem(CAMPAIGN_STORAGE_KEY);
      return;
    }
    const envelope: PersistedEnvelope = {
      version: CAMPAIGN_STORAGE_VERSION,
      state,
    };
    storage.setItem(CAMPAIGN_STORAGE_KEY, JSON.stringify(envelope));
  } catch {
    // Ignore storage quota or security restrictions safely
  }
}

export function campaignReducer(
  state: CampaignWorkflowState,
  action: CampaignAction
): CampaignWorkflowState {
  switch (action.type) {
    case "UPDATE_BRIEF": {
      if (areBriefsEqual(state.brief, action.payload)) {
        return state;
      }
      return {
        brief: {
          ...action.payload,
          creatorCategories: [...action.payload.creatorCategories],
        },
        analysis: null,
        optimization: null,
        stagePerformance: [],
        reallocationHistory: [],
      };
    }

    case "SAVE_ANALYSIS":
      return {
        ...state,
        analysis: action.payload,
      };

    case "SAVE_OPTIMIZATION":
      return {
        ...state,
        optimization: action.payload,
      };

    case "RECORD_PERFORMANCE": {
      const filtered = state.stagePerformance.filter(
        (entry) => entry.stage !== action.payload.stage
      );
      return {
        ...state,
        stagePerformance: [...filtered, action.payload].sort(
          (a, b) => a.stage - b.stage
        ),
      };
    }

    case "RECORD_REALLOCATION":
      return {
        ...state,
        reallocationHistory: [...state.reallocationHistory, action.payload],
      };

    case "RESET_CAMPAIGN":
      return INITIAL_CAMPAIGN_STATE;
  }
}

export interface CampaignStateContextValue {
  state: CampaignWorkflowState;
  updateBrief: (brief: CampaignFormValues) => void;
  saveAnalysis: (analysis: CampaignAnalysisPlaceholder) => void;
  saveOptimization: (optimization: OptimizationPlanPlaceholder) => void;
  recordPerformance: (entry: StagePerformanceEntryPlaceholder) => void;
  recordReallocation: (record: ReallocationRecordPlaceholder) => void;
  resetCampaign: () => void;
}

const CampaignStateContext = createContext<CampaignStateContextValue | null>(
  null
);

export function CampaignStateProvider({ children }: { children: ReactNode }) {
  const [state, dispatch] = useReducer(
    campaignReducer,
    undefined,
    () => loadInitialCampaignState()
  );

  useEffect(() => {
    persistCampaignState(state);
  }, [state]);

  const updateBrief = useCallback((brief: CampaignFormValues) => {
    dispatch({ type: "UPDATE_BRIEF", payload: brief });
  }, []);

  const saveAnalysis = useCallback((analysis: CampaignAnalysisPlaceholder) => {
    dispatch({ type: "SAVE_ANALYSIS", payload: analysis });
  }, []);

  const saveOptimization = useCallback(
    (optimization: OptimizationPlanPlaceholder) => {
      dispatch({ type: "SAVE_OPTIMIZATION", payload: optimization });
    },
    []
  );

  const recordPerformance = useCallback(
    (entry: StagePerformanceEntryPlaceholder) => {
      dispatch({ type: "RECORD_PERFORMANCE", payload: entry });
    },
    []
  );

  const recordReallocation = useCallback(
    (record: ReallocationRecordPlaceholder) => {
      dispatch({ type: "RECORD_REALLOCATION", payload: record });
    },
    []
  );

  const resetCampaign = useCallback(() => {
    persistCampaignState(INITIAL_CAMPAIGN_STATE);
    dispatch({ type: "RESET_CAMPAIGN" });
  }, []);

  const value = useMemo<CampaignStateContextValue>(
    () => ({
      state,
      updateBrief,
      saveAnalysis,
      saveOptimization,
      recordPerformance,
      recordReallocation,
      resetCampaign,
    }),
    [
      state,
      updateBrief,
      saveAnalysis,
      saveOptimization,
      recordPerformance,
      recordReallocation,
      resetCampaign,
    ]
  );

  return (
    <CampaignStateContext.Provider value={value}>
      {children}
    </CampaignStateContext.Provider>
  );
}

export function useCampaignState(): CampaignStateContextValue {
  const context = useContext(CampaignStateContext);
  if (!context) {
    throw new Error(
      "useCampaignState must be used within a CampaignStateProvider."
    );
  }
  return context;
}
