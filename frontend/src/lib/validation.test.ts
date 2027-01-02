import { describe, expect, it } from "vitest";
import {
  MAX_AUDIENCE_AGE,
  MAX_CAMPAIGN_NAME_LENGTH,
  MAX_DURATION_WEEKS,
  MIN_AUDIENCE_AGE,
  validateCampaignField,
  validateCampaignForm,
} from "@/lib/validation";
import type { CampaignFormValues } from "@/types/campaign";

function makeValidValues(): CampaignFormValues {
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
  };
}

describe("validateCampaignForm", () => {
  it("accepts a complete, valid campaign brief", () => {
    const result = validateCampaignForm(makeValidValues());
    expect(result.isValid).toBe(true);
    expect(result.errors).toEqual({});
    expect(result.firstErrorField).toBeNull();
  });

  it("rejects empty or whitespace-only campaign names and names over 80 chars", () => {
    const emptyRes = validateCampaignForm({
      ...makeValidValues(),
      campaignName: "   ",
    });
    expect(emptyRes.isValid).toBe(false);
    expect(emptyRes.errors.campaignName).toBeDefined();
    expect(emptyRes.firstErrorField).toBe("campaignName");

    const longRes = validateCampaignForm({
      ...makeValidValues(),
      campaignName: "A".repeat(MAX_CAMPAIGN_NAME_LENGTH + 1),
    });
    expect(longRes.isValid).toBe(false);
    expect(longRes.errors.campaignName).toContain("80");
  });

  it("requires a valid campaign category", () => {
    const res = validateCampaignForm({
      ...makeValidValues(),
      campaignCategory: "",
    });
    expect(res.isValid).toBe(false);
    expect(res.errors.campaignCategory).toBeDefined();
  });

  it("requires a positive numeric INR budget", () => {
    for (const badBudget of ["", "0", "-5000", "abc"]) {
      const res = validateCampaignForm({
        ...makeValidValues(),
        totalBudgetInr: badBudget,
      });
      expect(res.isValid).toBe(false);
      expect(res.errors.totalBudgetInr).toBeDefined();
    }
  });

  it("requires a valid positive whole-number duration within range", () => {
    for (const badDuration of ["", "0", "-2", "2.5", String(MAX_DURATION_WEEKS + 1)]) {
      const res = validateCampaignForm({
        ...makeValidValues(),
        durationWeeks: badDuration,
      });
      expect(res.isValid).toBe(false);
      expect(res.errors.durationWeeks).toBeDefined();
    }
  });

  it("validates audience age bounds and min <= max order", () => {
    const belowMin = validateCampaignForm({
      ...makeValidValues(),
      audienceAgeMin: String(MIN_AUDIENCE_AGE - 1),
    });
    expect(belowMin.errors.audienceAgeMin).toBeDefined();

    const aboveMax = validateCampaignForm({
      ...makeValidValues(),
      audienceAgeMax: String(MAX_AUDIENCE_AGE + 1),
    });
    expect(aboveMax.errors.audienceAgeMax).toBeDefined();

    const inverted = validateCampaignForm({
      ...makeValidValues(),
      audienceAgeMin: "40",
      audienceAgeMax: "25",
    });
    expect(inverted.isValid).toBe(false);
    expect(inverted.errors.audienceAgeMin).toContain("Minimum age");
  });

  it("requires target audience location", () => {
    const res = validateCampaignForm({
      ...makeValidValues(),
      audienceLocation: "   ",
    });
    expect(res.isValid).toBe(false);
    expect(res.errors.audienceLocation).toBeDefined();
  });

  it("validates objective, platform, and creator categories", () => {
    const invalidObj = validateCampaignForm({
      ...makeValidValues(),
      objective: "unknown" as CampaignFormValues["objective"],
    });
    expect(invalidObj.errors.objective).toBeDefined();

    const invalidPlatform = validateCampaignForm({
      ...makeValidValues(),
      preferredPlatform: "invalid_app" as CampaignFormValues["preferredPlatform"],
    });
    expect(invalidPlatform.errors.preferredPlatform).toBeDefined();

    const emptyCreators = validateCampaignForm({
      ...makeValidValues(),
      creatorCategories: [],
    });
    expect(emptyCreators.errors.creatorCategories).toBeDefined();

    const invalidCreators = validateCampaignForm({
      ...makeValidValues(),
      creatorCategories: ["Unknown Niche"],
    });
    expect(invalidCreators.errors.creatorCategories).toBeDefined();
  });

  it("clears field error when validateCampaignField is re-run with valid input", () => {
    const bad = { ...makeValidValues(), campaignName: "" };
    expect(validateCampaignField("campaignName", bad)).toBeDefined();

    const fixed = { ...bad, campaignName: "Festive Launch" };
    expect(validateCampaignField("campaignName", fixed)).toBeUndefined();
  });
});
