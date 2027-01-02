import { describe, expect, it } from "vitest";
import {
  CAMPAIGN_STORAGE_KEY,
  CAMPAIGN_STORAGE_VERSION,
  INITIAL_CAMPAIGN_STATE,
  campaignReducer,
  loadInitialCampaignState,
  persistCampaignState,
} from "@/hooks/useCampaignState";
import type { CampaignFormValues } from "@/types/campaign";
import type { CampaignWorkflowState } from "@/types/workflow";

function makeMemoryStorage(): Storage {
  const store = new Map<string, string>();
  return {
    get length() {
      return store.size;
    },
    clear() {
      store.clear();
    },
    getItem(key: string) {
      return store.get(key) ?? null;
    },
    key(index: number) {
      return Array.from(store.keys())[index] ?? null;
    },
    removeItem(key: string) {
      store.delete(key);
    },
    setItem(key: string, value: string) {
      store.set(key, value);
    },
  };
}

function makeBrief(overrides?: Partial<CampaignFormValues>): CampaignFormValues {
  return {
    campaignName: "Monsoon Skincare Launch",
    campaignCategory: "Beauty & Skincare",
    objective: "engagement",
    totalBudgetInr: "250000",
    audienceAgeMin: "18",
    audienceAgeMax: "34",
    audienceLocation: "Pan-India",
    preferredPlatform: "instagram",
    creatorCategories: ["Beauty & Skincare", "Fashion & Lifestyle"],
    durationWeeks: "6",
    ...overrides,
  };
}

function makePopulatedState(): CampaignWorkflowState {
  return {
    brief: makeBrief(),
    analysis: {
      is_synthetic: true,
      recommendations: [{ influencer_id: "INF-001", rank: 1 }],
    },
    optimization: {
      is_synthetic: true,
      solver_status: "optimal",
      constraints_passed: true,
      total_budget: 250000,
      total_allocated: 245000,
      unallocated_reserve: 5000,
      allocations: [{ influencer_id: "INF-001", allocated_budget: 60000 }],
    },
    stagePerformance: [
      {
        stage: 1,
        is_simulated: true,
        is_synthetic: true,
        cumulative_spent: 50000,
        remaining_budget: 200000,
        stage_decision: "advance",
        influencer_evaluations: [],
      },
    ],
    reallocationHistory: [
      {
        is_synthetic: true,
        cumulative_spent: 50000,
        remaining_budget: 200000,
        reallocated_total: 195000,
        unallocated_reserve: 5000,
        constraints_passed: true,
        allocations: [],
      },
    ],
  };
}

describe("useCampaignState reducer & persistence", () => {
  it("persists and restores valid versioned workflow state", () => {
    const storage = makeMemoryStorage();
    const populated = makePopulatedState();

    persistCampaignState(populated, storage);
    const restored = loadInitialCampaignState(storage);

    expect(restored).toEqual(populated);
  });

  it("handles malformed JSON, wrong version, and throwing storage safely", () => {
    const storage = makeMemoryStorage();

    storage.setItem(CAMPAIGN_STORAGE_KEY, "{not-valid-json");
    expect(loadInitialCampaignState(storage)).toEqual(INITIAL_CAMPAIGN_STATE);

    storage.setItem(
      CAMPAIGN_STORAGE_KEY,
      JSON.stringify({ version: CAMPAIGN_STORAGE_VERSION + 99, state: makePopulatedState() })
    );
    expect(loadInitialCampaignState(storage)).toEqual(INITIAL_CAMPAIGN_STATE);

    storage.setItem(
      CAMPAIGN_STORAGE_KEY,
      JSON.stringify({ version: CAMPAIGN_STORAGE_VERSION, state: { brief: "bad" } })
    );
    expect(loadInitialCampaignState(storage)).toEqual(INITIAL_CAMPAIGN_STATE);

    const throwingStorage: Storage = {
      ...makeMemoryStorage(),
      getItem() {
        throw new Error("SecurityError");
      },
      setItem() {
        throw new Error("QuotaExceededError");
      },
      removeItem() {
        throw new Error("SecurityError");
      },
    };
    expect(loadInitialCampaignState(throwingStorage)).toEqual(INITIAL_CAMPAIGN_STATE);
    expect(() => persistCampaignState(makePopulatedState(), throwingStorage)).not.toThrow();
  });

  it("rejects malformed entries inside stagePerformance and reallocationHistory", () => {
    const storage = makeMemoryStorage();
    const base = makePopulatedState();

    // Malformed stagePerformance entry (non-numeric stage & invalid evaluations)
    storage.setItem(
      CAMPAIGN_STORAGE_KEY,
      JSON.stringify({
        version: CAMPAIGN_STORAGE_VERSION,
        state: {
          ...base,
          stagePerformance: [{ stage: "1", stage_decision: "advance" }],
        },
      })
    );
    expect(loadInitialCampaignState(storage)).toEqual(INITIAL_CAMPAIGN_STATE);

    // Malformed stagePerformance evaluation item (non-object inside array)
    storage.setItem(
      CAMPAIGN_STORAGE_KEY,
      JSON.stringify({
        version: CAMPAIGN_STORAGE_VERSION,
        state: {
          ...base,
          stagePerformance: [
            {
              ...base.stagePerformance[0],
              influencer_evaluations: ["not-an-object"],
            },
          ],
        },
      })
    );
    expect(loadInitialCampaignState(storage)).toEqual(INITIAL_CAMPAIGN_STATE);

    // Malformed reallocationHistory entry (missing required numeric/boolean fields)
    storage.setItem(
      CAMPAIGN_STORAGE_KEY,
      JSON.stringify({
        version: CAMPAIGN_STORAGE_VERSION,
        state: {
          ...base,
          reallocationHistory: [{ is_synthetic: true, allocations: [] }],
        },
      })
    );
    expect(loadInitialCampaignState(storage)).toEqual(INITIAL_CAMPAIGN_STATE);

    // Malformed reallocationHistory allocation item (non-object inside allocations)
    storage.setItem(
      CAMPAIGN_STORAGE_KEY,
      JSON.stringify({
        version: CAMPAIGN_STORAGE_VERSION,
        state: {
          ...base,
          reallocationHistory: [
            {
              ...base.reallocationHistory[0],
              allocations: [123],
            },
          ],
        },
      })
    );
    expect(loadInitialCampaignState(storage)).toEqual(INITIAL_CAMPAIGN_STATE);
  });

  it("invalidates all downstream results and history when brief values change", () => {
    const populated = makePopulatedState();
    const nextState = campaignReducer(populated, {
      type: "UPDATE_BRIEF",
      payload: makeBrief({ totalBudgetInr: "300000" }),
    });

    expect(nextState.brief?.totalBudgetInr).toBe("300000");
    expect(nextState.analysis).toBeNull();
    expect(nextState.optimization).toBeNull();
    expect(nextState.stagePerformance).toEqual([]);
    expect(nextState.reallocationHistory).toEqual([]);
  });

  it("does NOT invalidate downstream results when brief values are unchanged", () => {
    const populated = makePopulatedState();
    const nextState = campaignReducer(populated, {
      type: "UPDATE_BRIEF",
      payload: makeBrief(),
    });

    expect(nextState).toBe(populated);
    expect(nextState.analysis).not.toBeNull();
    expect(nextState.optimization).not.toBeNull();
    expect(nextState.stagePerformance).toHaveLength(1);
    expect(nextState.reallocationHistory).toHaveLength(1);
  });

  it("saves analysis, optimization, stage performance, and reallocation history", () => {
    let state = campaignReducer(INITIAL_CAMPAIGN_STATE, {
      type: "UPDATE_BRIEF",
      payload: makeBrief(),
    });
    const populated = makePopulatedState();

    state = campaignReducer(state, {
      type: "SAVE_ANALYSIS",
      payload: populated.analysis!,
    });
    state = campaignReducer(state, {
      type: "SAVE_OPTIMIZATION",
      payload: populated.optimization!,
    });
    state = campaignReducer(state, {
      type: "RECORD_PERFORMANCE",
      payload: populated.stagePerformance[0],
    });
    state = campaignReducer(state, {
      type: "RECORD_REALLOCATION",
      payload: populated.reallocationHistory[0],
    });

    expect(state).toEqual(populated);
  });

  it("clears all state and removes persisted storage on reset", () => {
    const storage = makeMemoryStorage();
    const populated = makePopulatedState();
    persistCampaignState(populated, storage);
    expect(storage.getItem(CAMPAIGN_STORAGE_KEY)).not.toBeNull();

    const resetState = campaignReducer(populated, { type: "RESET_CAMPAIGN" });
    persistCampaignState(resetState, storage);

    expect(resetState).toEqual(INITIAL_CAMPAIGN_STATE);
    expect(storage.getItem(CAMPAIGN_STORAGE_KEY)).toBeNull();
  });
});
