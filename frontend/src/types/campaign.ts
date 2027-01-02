export type CampaignObjective = "awareness" | "engagement" | "conversions";

export type SocialPlatform =
  | "instagram"
  | "youtube"
  | "linkedin"
  | "multi_platform";

export interface CampaignFormValues {
  campaignName: string;
  campaignCategory: string;
  objective: CampaignObjective;
  totalBudgetInr: string;
  audienceAgeMin: string;
  audienceAgeMax: string;
  audienceLocation: string;
  preferredPlatform: SocialPlatform;
  creatorCategories: string[];
  durationWeeks: string;
}
