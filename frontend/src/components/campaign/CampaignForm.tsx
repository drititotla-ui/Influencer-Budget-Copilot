import { useState, type FormEvent } from "react";
import { AnimatePresence, motion } from "motion/react";
import {
  ArrowRight,
  Calendar,
  Check,
  ClipboardList,
  Eye,
  HeartHandshake,
  IndianRupee,
  Info,
  MapPin,
  RotateCcw,
  Share2,
  ShoppingBag,
  Users,
} from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select } from "@/components/ui/select";
import { MOTION_EASE, NAV_INDICATOR_SPRING } from "@/lib/motion";
import { cn } from "@/lib/utils";
import type {
  CampaignFormValues,
  CampaignObjective,
  SocialPlatform,
} from "@/types/campaign";

const CAMPAIGN_CATEGORIES: readonly string[] = [
  "Beauty & Skincare",
  "Fashion & Lifestyle",
  "Fitness & Wellness",
  "Tech & Gadgets",
  "Food & Beverage",
  "Personal Finance",
  "Education & Career",
  "Travel & Hospitality",
] as const;

const OBJECTIVE_OPTIONS: readonly {
  readonly value: CampaignObjective;
  readonly label: string;
  readonly hint: string;
  readonly icon: typeof Eye;
}[] = [
  {
    value: "awareness",
    label: "Awareness",
    hint: "Maximize reach & top-of-funnel impressions",
    icon: Eye,
  },
  {
    value: "engagement",
    label: "Engagement",
    hint: "Prioritize saves, shares & creator affinity",
    icon: HeartHandshake,
  },
  {
    value: "conversions",
    label: "Conversions",
    hint: "Optimize for clicks, sign-ups & sales",
    icon: ShoppingBag,
  },
] as const;

const PLATFORM_OPTIONS: readonly {
  readonly value: SocialPlatform;
  readonly label: string;
}[] = [
  { value: "instagram", label: "Instagram" },
  { value: "youtube", label: "YouTube" },
  { value: "linkedin", label: "LinkedIn" },
  { value: "multi_platform", label: "Multi-platform" },
] as const;

const CREATOR_CATEGORY_OPTIONS: readonly string[] = [
  "Beauty & Skincare",
  "Fashion & Lifestyle",
  "Tech & Gadgets",
  "Fitness & Wellness",
  "Food & Beverage",
  "Personal Finance",
  "Education",
  "Travel",
] as const;

const DURATION_PRESETS: readonly number[] = [2, 4, 6, 8, 12] as const;

const LOCATION_PRESETS: readonly string[] = [
  "Pan-India",
  "Metro Cities (Tier 1)",
  "Mumbai & Delhi NCR",
  "Bengaluru & Hyderabad",
] as const;

const INITIAL_VALUES: CampaignFormValues = {
  campaignName: "",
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

function formatInrPreview(rawValue: string): string | null {
  const numeric = Number(rawValue);
  if (!rawValue.trim() || !Number.isFinite(numeric) || numeric <= 0) {
    return null;
  }
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(numeric);
}

export function CampaignForm() {
  const [values, setValues] = useState<CampaignFormValues>(INITIAL_VALUES);
  const [submittedNotice, setSubmittedNotice] = useState(false);

  const formattedBudget = formatInrPreview(values.totalBudgetInr);
  const durationNum = Number(values.durationWeeks);
  const ageMinNum = Number(values.audienceAgeMin);
  const ageMaxNum = Number(values.audienceAgeMax);
  const hasValidAgeOrder =
    values.audienceAgeMin.trim() !== "" &&
    values.audienceAgeMax.trim() !== "" &&
    ageMinNum <= ageMaxNum;

  const updateField = <K extends keyof CampaignFormValues>(
    key: K,
    nextValue: CampaignFormValues[K]
  ) => {
    setSubmittedNotice(false);
    setValues((prev) => ({ ...prev, [key]: nextValue }));
  };

  const toggleCreatorCategory = (category: string) => {
    setSubmittedNotice(false);
    setValues((prev) => {
      const exists = prev.creatorCategories.includes(category);
      return {
        ...prev,
        creatorCategories: exists
          ? prev.creatorCategories.filter((item) => item !== category)
          : [...prev.creatorCategories, category],
      };
    });
  };

  const handleReset = () => {
    setValues(INITIAL_VALUES);
    setSubmittedNotice(false);
  };

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setSubmittedNotice(true);
  };

  return (
    <Card className="overflow-hidden border-border/90 bg-card shadow-(--shadow-elevated)">
      {/* Card Header Strip */}
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-lavender-border/60 bg-lavender/70 px-5 py-3.5 sm:px-6">
        <div className="flex items-center gap-2.5 text-xs font-semibold tracking-[-0.01em] text-foreground/90">
          <span className="flex size-6 items-center justify-center rounded-md border border-lavender-border/80 bg-card text-primary shadow-2xs">
            <ClipboardList className="size-3.5" aria-hidden="true" />
          </span>
          <span>Campaign Brief Configuration</span>
        </div>

        <div className="flex items-center gap-2">
          <Badge variant="lavender">Issue #14</Badge>
          <span className="hidden text-[11px] font-medium text-muted-foreground sm:inline">
            Currency: INR (₹)
          </span>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="divide-y divide-border-subtle">
        {/* Section 1: Identity & Objective */}
        <section
          aria-labelledby="section-identity"
          className="space-y-5 p-5 sm:p-6"
        >
          <div className="flex flex-wrap items-baseline justify-between gap-2">
            <div>
              <h2
                id="section-identity"
                className="text-sm font-semibold tracking-[-0.01em] text-foreground"
              >
                1. Campaign Identity &amp; Objective
              </h2>
              <p className="mt-0.5 text-xs text-muted-foreground">
                Name your campaign, pick its primary category, and set the optimization goal.
              </p>
            </div>
            <span className="text-[11px] font-medium text-muted-foreground">
              * Required fields
            </span>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div className="space-y-1.5">
              <Label htmlFor="campaign-name" required>
                Campaign name
              </Label>
              <Input
                id="campaign-name"
                name="campaignName"
                required
                maxLength={80}
                value={values.campaignName}
                onChange={(e) => updateField("campaignName", e.target.value)}
                placeholder="e.g., Monsoon Skincare Launch"
                aria-describedby="campaign-name-hint"
              />
              <div
                id="campaign-name-hint"
                className="flex items-center justify-between text-[11px] text-muted-foreground"
              >
                <span>Used to label your plan across workflow steps.</span>
                <span className="tabular-nums">
                  {values.campaignName.length}/80
                </span>
              </div>
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="campaign-category" required>
                Campaign category
              </Label>
              <Select
                id="campaign-category"
                name="campaignCategory"
                value={values.campaignCategory}
                onChange={(e) => updateField("campaignCategory", e.target.value)}
              >
                {CAMPAIGN_CATEGORIES.map((category) => (
                  <option key={category} value={category}>
                    {category}
                  </option>
                ))}
              </Select>
              <p className="text-[11px] text-muted-foreground">
                Primary product or brand vertical for campaign context.
              </p>
            </div>
          </div>

          {/* Objective Segmented Cards */}
          <div className="space-y-2">
            <Label required>Campaign objective</Label>
            <div
              role="radiogroup"
              aria-label="Campaign objective"
              className="grid gap-3 sm:grid-cols-3"
            >
              {OBJECTIVE_OPTIONS.map((option) => {
                const Icon = option.icon;
                const isSelected = values.objective === option.value;
                return (
                  <motion.button
                    key={option.value}
                    type="button"
                    role="radio"
                    aria-checked={isSelected}
                    whileTap={{ scale: 0.985 }}
                    onClick={() => updateField("objective", option.value)}
                    className={cn(
                      "group relative cursor-pointer rounded-xl border p-3.5 text-left transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                      isSelected
                        ? "border-transparent"
                        : "border-border bg-card hover:border-lavender-border hover:bg-lavender-muted/70"
                    )}
                  >
                    {isSelected && (
                      <motion.span
                        layoutId="campaign-objective-pill"
                        transition={NAV_INDICATOR_SPRING}
                        aria-hidden="true"
                        className="absolute inset-0 rounded-xl border border-lavender-border bg-lavender shadow-[0_6px_16px_-10px_rgb(39_32_111/0.25)]"
                      />
                    )}
                    <div className="relative z-10 flex items-start gap-3">
                      <span
                        className={cn(
                          "flex size-8 shrink-0 items-center justify-center rounded-lg border transition-colors",
                          isSelected
                            ? "hero-indigo-surface border-white/15 text-white shadow-2xs"
                            : "border-border bg-muted/60 text-muted-foreground group-hover:border-lavender-border group-hover:text-primary"
                        )}
                      >
                        <Icon className="size-4" aria-hidden="true" />
                      </span>
                      <div className="min-w-0">
                        <p className="text-[13.5px] font-semibold leading-tight text-foreground">
                          {option.label}
                        </p>
                        <p className="mt-1 text-[11.5px] leading-snug text-muted-foreground">
                          {option.hint}
                        </p>
                      </div>
                    </div>
                  </motion.button>
                );
              })}
            </div>
          </div>
        </section>

        {/* Section 2: Budget & Duration */}
        <section
          aria-labelledby="section-budget-duration"
          className="space-y-5 p-5 sm:p-6"
        >
          <div>
            <h2
              id="section-budget-duration"
              className="text-sm font-semibold tracking-[-0.01em] text-foreground"
            >
              2. Budget &amp; Duration
            </h2>
            <p className="mt-0.5 text-xs text-muted-foreground">
              Set the total INR budget ceiling and campaign timeline.
            </p>
          </div>

          <div className="grid gap-5 sm:grid-cols-2">
            <div className="space-y-1.5">
              <Label htmlFor="total-budget-inr" required>
                Total budget (INR)
              </Label>
              <div className="relative">
                <span
                  aria-hidden="true"
                  className="pointer-events-none absolute inset-y-0 left-0 flex w-9 items-center justify-center rounded-l-lg border-r border-input bg-lavender-muted text-primary"
                >
                  <IndianRupee className="size-3.5" />
                </span>
                <Input
                  id="total-budget-inr"
                  name="totalBudgetInr"
                  type="number"
                  min={1}
                  step={1000}
                  required
                  value={values.totalBudgetInr}
                  onChange={(e) => updateField("totalBudgetInr", e.target.value)}
                  placeholder="250000"
                  className="pl-11 tabular-nums"
                  aria-describedby="budget-inr-feedback"
                />
              </div>
              <p
                id="budget-inr-feedback"
                className="text-[11px] text-muted-foreground"
              >
                {formattedBudget ? (
                  <>
                    Formatted ceiling:{" "}
                    <span className="font-semibold text-primary tabular-nums">
                      {formattedBudget}
                    </span>
                  </>
                ) : (
                  "Enter a positive campaign budget in Indian Rupees."
                )}
              </p>
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="duration-weeks" required>
                Campaign duration (weeks)
              </Label>
              <div className="relative">
                <span
                  aria-hidden="true"
                  className="pointer-events-none absolute inset-y-0 left-0 flex w-9 items-center justify-center rounded-l-lg border-r border-input bg-lavender-muted text-primary"
                >
                  <Calendar className="size-3.5" />
                </span>
                <Input
                  id="duration-weeks"
                  name="durationWeeks"
                  type="number"
                  min={1}
                  max={52}
                  required
                  value={values.durationWeeks}
                  onChange={(e) => updateField("durationWeeks", e.target.value)}
                  placeholder="6"
                  className="pl-11 tabular-nums"
                />
              </div>

              <div className="flex flex-wrap items-center gap-1.5 pt-0.5">
                {DURATION_PRESETS.map((weeks) => {
                  const isActive = durationNum === weeks;
                  return (
                    <motion.button
                      key={weeks}
                      type="button"
                      whileTap={{ scale: 0.96 }}
                      onClick={() => updateField("durationWeeks", String(weeks))}
                      className={cn(
                        "cursor-pointer rounded-md border px-2 py-0.5 text-[11px] font-medium tabular-nums transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                        isActive
                          ? "border-lavender-border bg-lavender text-primary"
                          : "border-border bg-card text-muted-foreground hover:border-lavender-border hover:bg-lavender-muted"
                      )}
                    >
                      {weeks} wks
                    </motion.button>
                  );
                })}
              </div>
            </div>
          </div>
        </section>

        {/* Section 3: Audience & Creator Targeting */}
        <section
          aria-labelledby="section-targeting"
          className="space-y-5 p-5 sm:p-6"
        >
          <div>
            <h2
              id="section-targeting"
              className="text-sm font-semibold tracking-[-0.01em] text-foreground"
            >
              3. Audience &amp; Creator Targeting
            </h2>
            <p className="mt-0.5 text-xs text-muted-foreground">
              Specify target audience demographics, primary social platform, and creator niches.
            </p>
          </div>

          <div className="grid gap-5 sm:grid-cols-2">
            {/* Age Range */}
            <div className="space-y-1.5">
              <Label required>Target audience age range</Label>
              <div className="grid grid-cols-[1fr_auto_1fr] items-center gap-2">
                <Input
                  id="audience-age-min"
                  name="audienceAgeMin"
                  type="number"
                  min={13}
                  max={80}
                  required
                  aria-label="Minimum target age"
                  value={values.audienceAgeMin}
                  onChange={(e) => updateField("audienceAgeMin", e.target.value)}
                  placeholder="18"
                  className="tabular-nums"
                />
                <span className="text-xs font-medium text-muted-foreground">
                  to
                </span>
                <Input
                  id="audience-age-max"
                  name="audienceAgeMax"
                  type="number"
                  min={13}
                  max={80}
                  required
                  aria-label="Maximum target age"
                  value={values.audienceAgeMax}
                  onChange={(e) => updateField("audienceAgeMax", e.target.value)}
                  placeholder="34"
                  className="tabular-nums"
                />
              </div>
              <p className="text-[11px] text-muted-foreground">
                {hasValidAgeOrder ? (
                  <>
                    Selected bracket:{" "}
                    <span className="font-medium text-foreground tabular-nums">
                      {ageMinNum}–{ageMaxNum} years
                    </span>
                  </>
                ) : (
                  "Enter minimum and maximum audience ages."
                )}
              </p>
            </div>

            {/* Target Location */}
            <div className="space-y-1.5">
              <Label htmlFor="audience-location" required>
                Target audience location
              </Label>
              <div className="relative">
                <span
                  aria-hidden="true"
                  className="pointer-events-none absolute inset-y-0 left-0 flex w-9 items-center justify-center rounded-l-lg border-r border-input bg-lavender-muted text-primary"
                >
                  <MapPin className="size-3.5" />
                </span>
                <Input
                  id="audience-location"
                  name="audienceLocation"
                  required
                  value={values.audienceLocation}
                  onChange={(e) =>
                    updateField("audienceLocation", e.target.value)
                  }
                  placeholder="e.g., Pan-India or Mumbai & Delhi NCR"
                  className="pl-11"
                />
              </div>
              <div className="flex flex-wrap items-center gap-1.5 pt-0.5">
                {LOCATION_PRESETS.map((loc) => {
                  const isActive = values.audienceLocation === loc;
                  return (
                    <motion.button
                      key={loc}
                      type="button"
                      whileTap={{ scale: 0.96 }}
                      onClick={() => updateField("audienceLocation", loc)}
                      className={cn(
                        "cursor-pointer rounded-md border px-2 py-0.5 text-[11px] font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                        isActive
                          ? "border-lavender-border bg-lavender text-primary"
                          : "border-border bg-card text-muted-foreground hover:border-lavender-border hover:bg-lavender-muted"
                      )}
                    >
                      {loc}
                    </motion.button>
                  );
                })}
              </div>
            </div>
          </div>

          {/* Preferred Social Platform */}
          <div className="space-y-2">
            <Label required>Preferred social platform</Label>
            <div
              role="radiogroup"
              aria-label="Preferred social platform"
              className="flex flex-wrap gap-2"
            >
              {PLATFORM_OPTIONS.map((platform) => {
                const isSelected = values.preferredPlatform === platform.value;
                return (
                  <motion.button
                    key={platform.value}
                    type="button"
                    role="radio"
                    aria-checked={isSelected}
                    whileTap={{ scale: 0.97 }}
                    onClick={() =>
                      updateField("preferredPlatform", platform.value)
                    }
                    className={cn(
                      "inline-flex cursor-pointer items-center gap-2 rounded-lg border px-3.5 py-2 text-[13px] font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                      isSelected
                        ? "border-lavender-border bg-lavender text-primary shadow-2xs"
                        : "border-border bg-card text-muted-foreground hover:border-lavender-border hover:bg-lavender-muted/70 hover:text-foreground"
                    )}
                  >
                    <Share2 className="size-3.5" aria-hidden="true" />
                    <span>{platform.label}</span>
                  </motion.button>
                );
              })}
            </div>
          </div>

          {/* Creator Categories */}
          <div className="space-y-2">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <Label>Creator categories</Label>
              <span className="inline-flex items-center gap-1 text-[11px] font-medium text-muted-foreground tabular-nums">
                <Users className="size-3 text-primary" aria-hidden="true" />
                {values.creatorCategories.length} selected
              </span>
            </div>

            <div className="flex flex-wrap gap-2">
              {CREATOR_CATEGORY_OPTIONS.map((category) => {
                const isSelected = values.creatorCategories.includes(category);
                return (
                  <motion.button
                    key={category}
                    type="button"
                    aria-pressed={isSelected}
                    whileTap={{ scale: 0.96 }}
                    onClick={() => toggleCreatorCategory(category)}
                    className={cn(
                      "inline-flex cursor-pointer items-center gap-1.5 rounded-full border px-3 py-1.5 text-xs font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                      isSelected
                        ? "border-lavender-border bg-lavender text-primary"
                        : "border-border bg-card text-muted-foreground hover:border-lavender-border hover:bg-lavender-muted/70 hover:text-foreground"
                    )}
                  >
                    {isSelected && (
                      <Check className="size-3 text-primary" aria-hidden="true" />
                    )}
                    <span>{category}</span>
                  </motion.button>
                );
              })}
            </div>
            <p className="text-[11px] text-muted-foreground">
              Select one or more creator niches to match against the synthetic influencer pool.
            </p>
          </div>
        </section>

        {/* Form Submission Feedback & Prominent CTA */}
        <div className="space-y-4 bg-lavender-muted/45 p-5 sm:p-6">
          <AnimatePresence>
            {submittedNotice && (
              <motion.div
                initial={{ opacity: 0, y: 6 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -4 }}
                transition={{ duration: 0.2, ease: MOTION_EASE }}
                role="status"
                className="flex items-start gap-2.5 rounded-lg border border-info-border bg-info px-3.5 py-3 text-xs leading-relaxed text-info-foreground"
              >
                <Info
                  className="mt-0.5 size-4 shrink-0 text-info-accent"
                  aria-hidden="true"
                />
                <p>
                  <span className="font-semibold">Form inputs captured locally.</span>{" "}
                  Guardrail validation (Issue #15), browser state persistence (Issue #16),
                  and live recommendation analysis (Issue #39) will connect to this CTA.
                </p>
              </motion.div>
            )}
          </AnimatePresence>

          <div className="flex flex-col-reverse gap-3 sm:flex-row sm:items-center sm:justify-between">
            <Button
              type="button"
              variant="outline"
              onClick={handleReset}
              className="justify-center sm:justify-start"
            >
              <RotateCcw className="size-3.5" aria-hidden="true" />
              <span>Reset defaults</span>
            </Button>

            <Button
              type="submit"
              size="lg"
              className="group justify-center sm:min-w-[240px]"
            >
              <span>Proceed to Recommendations</span>
              <ArrowRight
                className="size-4 transition-transform duration-150 group-hover:translate-x-0.5"
                aria-hidden="true"
              />
            </Button>
          </div>
        </div>
      </form>
    </Card>
  );
}
