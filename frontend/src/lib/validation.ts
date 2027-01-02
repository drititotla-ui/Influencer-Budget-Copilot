import type {
  CampaignFormValues,
  CampaignObjective,
  SocialPlatform,
} from "@/types/campaign";

export const MAX_CAMPAIGN_NAME_LENGTH = 80;
export const MIN_AUDIENCE_AGE = 13;
export const MAX_AUDIENCE_AGE = 80;
export const MIN_DURATION_WEEKS = 1;
export const MAX_DURATION_WEEKS = 52;

export const VALID_CAMPAIGN_CATEGORIES: readonly string[] = [
  "Beauty & Skincare",
  "Fashion & Lifestyle",
  "Fitness & Wellness",
  "Tech & Gadgets",
  "Food & Beverage",
  "Personal Finance",
  "Education & Career",
  "Travel & Hospitality",
] as const;

export const VALID_OBJECTIVES: readonly CampaignObjective[] = [
  "awareness",
  "engagement",
  "conversions",
] as const;

export const VALID_PLATFORMS: readonly SocialPlatform[] = [
  "instagram",
  "youtube",
  "linkedin",
  "multi_platform",
] as const;

export const VALID_CREATOR_CATEGORIES: readonly string[] = [
  "Beauty & Skincare",
  "Fashion & Lifestyle",
  "Tech & Gadgets",
  "Fitness & Wellness",
  "Food & Beverage",
  "Personal Finance",
  "Education",
  "Travel",
] as const;

export type CampaignFieldKey =
  | "campaignName"
  | "campaignCategory"
  | "objective"
  | "totalBudgetInr"
  | "durationWeeks"
  | "audienceAgeMin"
  | "audienceAgeMax"
  | "audienceLocation"
  | "preferredPlatform"
  | "creatorCategories";

export type CampaignValidationErrors = Partial<Record<CampaignFieldKey, string>>;

export interface CampaignValidationResult {
  isValid: boolean;
  errors: CampaignValidationErrors;
  firstErrorField: CampaignFieldKey | null;
}

const FIELD_ORDER: readonly CampaignFieldKey[] = [
  "campaignName",
  "campaignCategory",
  "objective",
  "totalBudgetInr",
  "durationWeeks",
  "audienceAgeMin",
  "audienceAgeMax",
  "audienceLocation",
  "preferredPlatform",
  "creatorCategories",
] as const;

function parseStrictNumber(raw: string): number | null {
  const trimmed = raw.trim();
  if (!trimmed) {
    return null;
  }
  const num = Number(trimmed);
  return Number.isFinite(num) ? num : null;
}

function validateAgeBound(
  raw: string,
  label: "Minimum" | "Maximum"
): string | undefined {
  const num = parseStrictNumber(raw);
  if (num === null) {
    return `${label} age is required.`;
  }
  if (!Number.isInteger(num)) {
    return `${label} age must be a whole number.`;
  }
  if (num < MIN_AUDIENCE_AGE || num > MAX_AUDIENCE_AGE) {
    return `${label} age must be between ${MIN_AUDIENCE_AGE} and ${MAX_AUDIENCE_AGE}.`;
  }
  return undefined;
}

export function validateCampaignField(
  field: CampaignFieldKey,
  values: CampaignFormValues
): string | undefined {
  switch (field) {
    case "campaignName": {
      const trimmed = values.campaignName.trim();
      if (!trimmed) {
        return "Campaign name is required.";
      }
      if (trimmed.length > MAX_CAMPAIGN_NAME_LENGTH) {
        return `Campaign name must be ${MAX_CAMPAIGN_NAME_LENGTH} characters or fewer.`;
      }
      return undefined;
    }

    case "campaignCategory": {
      const trimmed = values.campaignCategory.trim();
      if (!trimmed || !VALID_CAMPAIGN_CATEGORIES.includes(trimmed)) {
        return "Please select a valid campaign category.";
      }
      return undefined;
    }

    case "objective": {
      if (!VALID_OBJECTIVES.includes(values.objective)) {
        return "Please select a valid campaign objective.";
      }
      return undefined;
    }

    case "totalBudgetInr": {
      const budget = parseStrictNumber(values.totalBudgetInr);
      if (budget === null) {
        return "Total budget in INR is required.";
      }
      if (budget <= 0) {
        return "Total budget must be greater than zero";
      }
      return undefined;
    }

    case "durationWeeks": {
      const weeks = parseStrictNumber(values.durationWeeks);
      if (weeks === null) {
        return "Campaign duration is required.";
      }
      if (!Number.isInteger(weeks) || weeks < MIN_DURATION_WEEKS) {
        return "Duration must be at least 1 whole week.";
      }
      if (weeks > MAX_DURATION_WEEKS) {
        return `Duration cannot exceed ${MAX_DURATION_WEEKS} weeks.`;
      }
      return undefined;
    }

    case "audienceAgeMin": {
      const boundError = validateAgeBound(values.audienceAgeMin, "Minimum");
      if (boundError) {
        return boundError;
      }
      const minAge = parseStrictNumber(values.audienceAgeMin);
      const maxAge = parseStrictNumber(values.audienceAgeMax);
      if (
        minAge !== null &&
        maxAge !== null &&
        Number.isInteger(maxAge) &&
        maxAge >= MIN_AUDIENCE_AGE &&
        maxAge <= MAX_AUDIENCE_AGE &&
        minAge > maxAge
      ) {
        return "Minimum age cannot exceed maximum age.";
      }
      return undefined;
    }

    case "audienceAgeMax": {
      return validateAgeBound(values.audienceAgeMax, "Maximum");
    }

    case "audienceLocation": {
      if (!values.audienceLocation.trim()) {
        return "Target audience location is required.";
      }
      return undefined;
    }

    case "preferredPlatform": {
      if (!VALID_PLATFORMS.includes(values.preferredPlatform)) {
        return "Please select a supported social platform.";
      }
      return undefined;
    }

    case "creatorCategories": {
      if (values.creatorCategories.length === 0) {
        return "Select at least one creator category.";
      }
      const allValid = values.creatorCategories.every((cat) =>
        VALID_CREATOR_CATEGORIES.includes(cat)
      );
      if (!allValid) {
        return "One or more selected creator categories are invalid.";
      }
      return undefined;
    }
  }
}

export function validateCampaignForm(
  values: CampaignFormValues
): CampaignValidationResult {
  const errors: CampaignValidationErrors = {};
  let firstErrorField: CampaignFieldKey | null = null;

  for (const field of FIELD_ORDER) {
    const message = validateCampaignField(field, values);
    if (message) {
      errors[field] = message;
      if (firstErrorField === null) {
        firstErrorField = field;
      }
    }
  }

  return {
    isValid: firstErrorField === null,
    errors,
    firstErrorField,
  };
}
