import { useEffect, useRef, useState, type FormEvent } from "react";
import { AnimatePresence, motion } from "motion/react";
import {
  AlertCircle,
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
import { useCampaignState } from "@/hooks/useCampaignState";
import { MOTION_EASE, NAV_INDICATOR_SPRING } from "@/lib/motion";
import { cn } from "@/lib/utils";
import {
  MAX_AUDIENCE_AGE,
  MAX_CAMPAIGN_NAME_LENGTH,
  MAX_DURATION_WEEKS,
  MIN_AUDIENCE_AGE,
  MIN_DURATION_WEEKS,
  VALID_CAMPAIGN_CATEGORIES,
  VALID_CREATOR_CATEGORIES,
  validateCampaignField,
  validateCampaignForm,
  type CampaignFieldKey,
  type CampaignValidationErrors,
} from "@/lib/validation";
import type {
  CampaignFormValues,
  CampaignObjective,
  SocialPlatform,
} from "@/types/campaign";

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

const FIELD_ELEMENT_IDS: Record<CampaignFieldKey, string> = {
  campaignName: "campaign-name",
  campaignCategory: "campaign-category",
  objective: "campaign-objective-group",
  totalBudgetInr: "total-budget-inr",
  durationWeeks: "duration-weeks",
  audienceAgeMin: "audience-age-min",
  audienceAgeMax: "audience-age-max",
  audienceLocation: "audience-location",
  preferredPlatform: "preferred-platform-group",
  creatorCategories: "creator-categories-group",
};

const ERROR_INPUT_CLASS =
  "border-destructive focus-visible:border-destructive focus-visible:ring-destructive/20";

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

function FieldError({ id, message }: { id: string; message?: string }) {
  if (!message) {
    return null;
  }
  return (
    <p
      id={id}
      role="alert"
      className="flex items-center gap-1.5 text-xs font-medium text-destructive"
    >
      <AlertCircle className="size-3.5 shrink-0" aria-hidden="true" />
      <span>{message}</span>
    </p>
  );
}

export function CampaignForm() {
  const { state, updateBrief, resetCampaign } = useCampaignState();
  const [values, setValues] = useState<CampaignFormValues>(
    () => state.brief ?? INITIAL_VALUES
  );
  const [errors, setErrors] = useState<CampaignValidationErrors>({});
  const [submittedNotice, setSubmittedNotice] = useState(false);
  const [confirmingReset, setConfirmingReset] = useState(false);
  const formRef = useRef<HTMLFormElement>(null);

  useEffect(() => {
    if (state.brief) {
      setValues(state.brief);
    }
  }, [state.brief]);

  const formattedBudget = formatInrPreview(values.totalBudgetInr);
  const durationNum = Number(values.durationWeeks);
  const ageMinNum = Number(values.audienceAgeMin);
  const ageMaxNum = Number(values.audienceAgeMax);
  const hasValidAgeOrder =
    values.audienceAgeMin.trim() !== "" &&
    values.audienceAgeMax.trim() !== "" &&
    Number.isInteger(ageMinNum) &&
    Number.isInteger(ageMaxNum) &&
    ageMinNum >= MIN_AUDIENCE_AGE &&
    ageMaxNum <= MAX_AUDIENCE_AGE &&
    ageMinNum <= ageMaxNum;

  const errorCount = Object.keys(errors).length;

  const syncFieldError = (
    field: CampaignFieldKey,
    nextValues: CampaignFormValues
  ) => {
    setErrors((prev) => {
      const nextErrors = { ...prev };
      const fieldsToCheck: CampaignFieldKey[] =
        field === "audienceAgeMin" || field === "audienceAgeMax"
          ? ["audienceAgeMin", "audienceAgeMax"]
          : [field];

      for (const key of fieldsToCheck) {
        if (prev[key] !== undefined) {
          const msg = validateCampaignField(key, nextValues);
          if (msg) {
            nextErrors[key] = msg;
          } else {
            delete nextErrors[key];
          }
        }
      }
      return nextErrors;
    });
  };

  const updateField = <K extends keyof CampaignFormValues>(
    key: K,
    nextValue: CampaignFormValues[K]
  ) => {
    setSubmittedNotice(false);
    setConfirmingReset(false);
    const nextValues = { ...values, [key]: nextValue };
    setValues(nextValues);
    syncFieldError(key, nextValues);
  };

  const toggleCreatorCategory = (category: string) => {
    setSubmittedNotice(false);
    setConfirmingReset(false);
    const exists = values.creatorCategories.includes(category);
    const nextCategories = exists
      ? values.creatorCategories.filter((item) => item !== category)
      : [...values.creatorCategories, category];
    const nextValues = { ...values, creatorCategories: nextCategories };
    setValues(nextValues);
    syncFieldError("creatorCategories", nextValues);
  };

  const handleConfirmReset = () => {
    resetCampaign();
    setValues(INITIAL_VALUES);
    setErrors({});
    setSubmittedNotice(false);
    setConfirmingReset(false);
  };

  const focusFirstInvalidField = (firstField: CampaignFieldKey) => {
    const targetId = FIELD_ELEMENT_IDS[firstField];
    const element =
      formRef.current?.querySelector<HTMLElement>(`#${targetId}`) ??
      document.getElementById(targetId);

    if (!element) {
      return;
    }

    element.scrollIntoView({ behavior: "smooth", block: "center" });
    const focusTarget =
      element.matches("input, select, button, textarea")
        ? element
        : element.querySelector<HTMLElement>("button, input, select");
    focusTarget?.focus({ preventScroll: true });
  };

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const result = validateCampaignForm(values);

    if (!result.isValid) {
      setErrors(result.errors);
      setSubmittedNotice(false);
      if (result.firstErrorField) {
        focusFirstInvalidField(result.firstErrorField);
      }
      return;
    }

    setErrors({});
    updateBrief(values);
    setConfirmingReset(false);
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
          <Badge variant="lavender">Issue #14–#16</Badge>
          <span className="hidden text-[11px] font-medium text-muted-foreground sm:inline">
            Currency: INR
          </span>
        </div>
      </div>

      <form
        ref={formRef}
        onSubmit={handleSubmit}
        noValidate
        className="divide-y divide-border-subtle"
      >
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
                maxLength={MAX_CAMPAIGN_NAME_LENGTH}
                value={values.campaignName}
                onChange={(e) => updateField("campaignName", e.target.value)}
                placeholder="e.g., Monsoon Skincare Launch"
                aria-invalid={Boolean(errors.campaignName)}
                aria-describedby={
                  errors.campaignName
                    ? "campaign-name-error campaign-name-hint"
                    : "campaign-name-hint"
                }
                className={errors.campaignName ? ERROR_INPUT_CLASS : undefined}
              />
              <FieldError
                id="campaign-name-error"
                message={errors.campaignName}
              />
              <div
                id="campaign-name-hint"
                className="flex items-center justify-between text-[11px] text-muted-foreground"
              >
                <span>Used to label your plan across workflow steps.</span>
                <span className="tabular-nums">
                  {values.campaignName.length}/{MAX_CAMPAIGN_NAME_LENGTH}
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
                aria-invalid={Boolean(errors.campaignCategory)}
                aria-describedby={
                  errors.campaignCategory ? "campaign-category-error" : undefined
                }
                className={errors.campaignCategory ? ERROR_INPUT_CLASS : undefined}
              >
                {VALID_CAMPAIGN_CATEGORIES.map((category) => (
                  <option key={category} value={category}>
                    {category}
                  </option>
                ))}
              </Select>
              <FieldError
                id="campaign-category-error"
                message={errors.campaignCategory}
              />
              <p className="text-[11px] text-muted-foreground">
                Primary product or brand vertical for campaign context.
              </p>
            </div>
          </div>

          {/* Objective Segmented Cards */}
          <div className="space-y-2">
            <Label required>Campaign objective</Label>
            <div
              id="campaign-objective-group"
              role="radiogroup"
              aria-label="Campaign objective"
              aria-invalid={Boolean(errors.objective)}
              aria-describedby={
                errors.objective ? "campaign-objective-error" : undefined
              }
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
            <FieldError
              id="campaign-objective-error"
              message={errors.objective}
            />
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
                  value={values.totalBudgetInr}
                  onChange={(e) => updateField("totalBudgetInr", e.target.value)}
                  placeholder="250000"
                  aria-invalid={Boolean(errors.totalBudgetInr)}
                  aria-describedby={
                    errors.totalBudgetInr
                      ? "total-budget-error budget-inr-feedback"
                      : "budget-inr-feedback"
                  }
                  className={cn(
                    "pl-11 tabular-nums",
                    errors.totalBudgetInr && ERROR_INPUT_CLASS
                  )}
                />
              </div>
              <FieldError
                id="total-budget-error"
                message={errors.totalBudgetInr}
              />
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
                  min={MIN_DURATION_WEEKS}
                  max={MAX_DURATION_WEEKS}
                  value={values.durationWeeks}
                  onChange={(e) => updateField("durationWeeks", e.target.value)}
                  placeholder="6"
                  aria-invalid={Boolean(errors.durationWeeks)}
                  aria-describedby={
                    errors.durationWeeks ? "duration-weeks-error" : undefined
                  }
                  className={cn(
                    "pl-11 tabular-nums",
                    errors.durationWeeks && ERROR_INPUT_CLASS
                  )}
                />
              </div>
              <FieldError
                id="duration-weeks-error"
                message={errors.durationWeeks}
              />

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
                  min={MIN_AUDIENCE_AGE}
                  max={MAX_AUDIENCE_AGE}
                  aria-label="Minimum target age"
                  aria-invalid={Boolean(errors.audienceAgeMin)}
                  aria-describedby={
                    errors.audienceAgeMin ? "audience-age-error" : undefined
                  }
                  value={values.audienceAgeMin}
                  onChange={(e) => updateField("audienceAgeMin", e.target.value)}
                  placeholder="18"
                  className={cn(
                    "tabular-nums",
                    errors.audienceAgeMin && ERROR_INPUT_CLASS
                  )}
                />
                <span className="text-xs font-medium text-muted-foreground">
                  to
                </span>
                <Input
                  id="audience-age-max"
                  name="audienceAgeMax"
                  type="number"
                  min={MIN_AUDIENCE_AGE}
                  max={MAX_AUDIENCE_AGE}
                  aria-label="Maximum target age"
                  aria-invalid={Boolean(errors.audienceAgeMax)}
                  aria-describedby={
                    errors.audienceAgeMax ? "audience-age-error" : undefined
                  }
                  value={values.audienceAgeMax}
                  onChange={(e) => updateField("audienceAgeMax", e.target.value)}
                  placeholder="34"
                  className={cn(
                    "tabular-nums",
                    errors.audienceAgeMax && ERROR_INPUT_CLASS
                  )}
                />
              </div>
              <FieldError
                id="audience-age-error"
                message={errors.audienceAgeMin ?? errors.audienceAgeMax}
              />
              <p className="text-[11px] text-muted-foreground">
                {hasValidAgeOrder ? (
                  <>
                    Selected bracket:{" "}
                    <span className="font-medium text-foreground tabular-nums">
                      {ageMinNum} to {ageMaxNum} years
                    </span>
                  </>
                ) : (
                  "Supported range: 13-80 years (minimum <= maximum)."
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
                  value={values.audienceLocation}
                  onChange={(e) =>
                    updateField("audienceLocation", e.target.value)
                  }
                  placeholder="e.g., Pan-India or Mumbai & Delhi NCR"
                  aria-invalid={Boolean(errors.audienceLocation)}
                  aria-describedby={
                    errors.audienceLocation ? "audience-location-error" : undefined
                  }
                  className={cn(
                    "pl-11",
                    errors.audienceLocation && ERROR_INPUT_CLASS
                  )}
                />
              </div>
              <FieldError
                id="audience-location-error"
                message={errors.audienceLocation}
              />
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
              id="preferred-platform-group"
              role="radiogroup"
              aria-label="Preferred social platform"
              aria-invalid={Boolean(errors.preferredPlatform)}
              aria-describedby={
                errors.preferredPlatform ? "preferred-platform-error" : undefined
              }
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
            <FieldError
              id="preferred-platform-error"
              message={errors.preferredPlatform}
            />
          </div>

          {/* Creator Categories */}
          <div className="space-y-2">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <Label required>Creator categories</Label>
              <span className="inline-flex items-center gap-1 text-[11px] font-medium text-muted-foreground tabular-nums">
                <Users className="size-3 text-primary" aria-hidden="true" />
                {values.creatorCategories.length} selected
              </span>
            </div>

            <div
              id="creator-categories-group"
              aria-invalid={Boolean(errors.creatorCategories)}
              aria-describedby={
                errors.creatorCategories ? "creator-categories-error" : undefined
              }
              className={cn(
                "flex flex-wrap gap-2 rounded-xl p-1 -m-1 transition-colors",
                errors.creatorCategories && "ring-1 ring-destructive/50"
              )}
            >
              {VALID_CREATOR_CATEGORIES.map((category) => {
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
            <FieldError
              id="creator-categories-error"
              message={errors.creatorCategories}
            />
            <p className="text-[11px] text-muted-foreground">
              Select one or more creator niches to match against the synthetic influencer pool.
            </p>
          </div>
        </section>

        {/* Form Submission Feedback & Prominent CTA */}
        <div className="space-y-4 bg-lavender-muted/45 p-5 sm:p-6">
          <AnimatePresence mode="wait">
            {errorCount > 0 && (
              <motion.div
                key="validation-summary"
                initial={{ opacity: 0, y: 6 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -4 }}
                transition={{ duration: 0.18, ease: MOTION_EASE }}
                role="alert"
                className="flex items-start gap-2.5 rounded-lg border border-destructive/35 bg-destructive/8 px-3.5 py-3 text-xs leading-relaxed text-destructive"
              >
                <AlertCircle
                  className="mt-0.5 size-4 shrink-0"
                  aria-hidden="true"
                />
                <p>
                  <span className="font-semibold">
                    {errorCount === 1
                      ? "1 field needs attention."
                      : `${errorCount} fields need attention.`}
                  </span>{" "}
                  Please fix the highlighted inputs above before proceeding.
                </p>
              </motion.div>
            )}

            {errorCount === 0 && submittedNotice && (
              <motion.div
                key="submitted-notice"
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
                  <span className="font-semibold">
                    Campaign brief saved to browser session.
                  </span>{" "}
                  Live recommendation analysis (Issue #39) will connect to this CTA.
                </p>
              </motion.div>
            )}
          </AnimatePresence>

          <div className="flex flex-col-reverse gap-3 sm:flex-row sm:items-center sm:justify-between">
            {confirmingReset ? (
              <div
                role="alertdialog"
                aria-label="Confirm campaign reset"
                className="flex flex-wrap items-center gap-2"
              >
                <span className="text-xs font-medium text-foreground">
                  Clear saved brief &amp; downstream state?
                </span>
                <Button
                  type="button"
                  size="sm"
                  variant="destructive"
                  onClick={handleConfirmReset}
                >
                  Confirm reset
                </Button>
                <Button
                  type="button"
                  size="sm"
                  variant="outline"
                  onClick={() => setConfirmingReset(false)}
                >
                  Cancel
                </Button>
              </div>
            ) : (
              <Button
                type="button"
                variant="outline"
                onClick={() => setConfirmingReset(true)}
                className="justify-center sm:justify-start"
              >
                <RotateCcw className="size-3.5" aria-hidden="true" />
                <span>Reset campaign</span>
              </Button>
            )}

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
