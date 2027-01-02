import { useState } from "react";
import { AnimatePresence, motion } from "motion/react";
import { ChevronDown, FlaskConical, ShieldAlert } from "lucide-react";
import { MOTION_EASE } from "@/lib/motion";
import { cn } from "@/lib/utils";

export type DisclosureVariant =
  | "dataset"
  | "predictions"
  | "optimization"
  | "staged"
  | "simulated";

export interface SyntheticDataNoticeProps {
  compact?: boolean;
  variant?: DisclosureVariant;
  className?: string;
}

interface DisclosureCopy {
  readonly badge: string;
  readonly title: string;
  readonly summary: string;
}

const VARIANT_COPY: Record<DisclosureVariant, DisclosureCopy> = {
  dataset: {
    badge: "Synthetic Dataset",
    title: "Synthetic creator data & illustrative planning",
    summary:
      "Influencer profiles and baseline metrics are synthetic (not real creator data). Downstream predictions and performance results are illustrative, not guaranteed.",
  },
  predictions: {
    badge: "Synthetic · ML Estimates",
    title: "ML predictions on synthetic creator profiles",
    summary:
      "Recommended creators come from a synthetic dataset, not real accounts. Predicted reach, engagement, and ROI are simulated estimates (never guaranteed outcomes).",
  },
  optimization: {
    badge: "Illustrative Estimates",
    title: "Budget allocations based on synthetic estimates",
    summary:
      "Spend plans optimize over synthetic creator profiles and modeled return estimates. Expected returns are illustrative only and not guaranteed in live campaigns.",
  },
  staged: {
    badge: "Illustrative Rollout",
    title: "Staged investment uses synthetic model priors",
    summary:
      "Stage tranches and gate thresholds rely on synthetic baseline data and modeled confidence. Actual campaign outcomes are not guaranteed.",
  },
  simulated: {
    badge: "Simulated Results",
    title: "Simulated performance & illustrative reallocation",
    summary:
      "Performance evaluations and demo metrics are simulated against synthetic creator priors. Reallocation outputs are illustrative planning aids, not guaranteed results.",
  },
};

const DISCLOSURE_PRINCIPLES: readonly {
  readonly title: string;
  readonly detail: string;
}[] = [
  {
    title: "Synthetic creator data",
    detail:
      "Profiles, audience tiers, and baseline metrics are synthetic (not real creator data or scraped social accounts).",
  },
  {
    title: "Illustrative predictions",
    detail:
      "ML engagement, conversion, and ROI projections are statistical estimates for planning (never guaranteed outcomes).",
  },
  {
    title: "Simulated performance",
    detail:
      "Demo stage entries and reallocation comparisons are simulated and illustrative, clearly distinct from live campaign actuals.",
  },
] as const;

export function SyntheticDataNotice({
  compact = false,
  variant = "dataset",
  className,
}: SyntheticDataNoticeProps) {
  const [expanded, setExpanded] = useState(false);

  if (compact) {
    return (
      <div
        role="note"
        aria-label="Synthetic data notice"
        className={cn(
          "rounded-lg border border-info-border bg-info px-3 py-2.5 text-info-foreground shadow-[0_1px_2px_0_rgb(36_59_85/0.05)]",
          className
        )}
      >
        <div className="flex items-start gap-2">
          <span className="mt-0.5 flex size-5 shrink-0 items-center justify-center rounded-md bg-white/75">
            <FlaskConical
              className="size-3 text-info-accent"
              aria-hidden="true"
            />
          </span>
          <div className="space-y-0.5">
            <p className="text-[11.5px] font-semibold leading-tight">
              Synthetic &amp; Simulated Data
            </p>
            <p className="text-[11px] leading-snug text-info-foreground/85">
              Not real creators. Predictions &amp; results are illustrative, not guaranteed.
            </p>
          </div>
        </div>
      </div>
    );
  }

  const copy = VARIANT_COPY[variant];

  return (
    <div
      role="note"
      aria-label={copy.title}
      className={cn(
        "overflow-hidden rounded-xl border border-info-border border-l-[3px] border-l-info-accent bg-info text-info-foreground shadow-[0_2px_8px_-4px_rgb(36_59_85/0.1),inset_0_1px_0_0_rgb(255_255_255/0.7)]",
        className
      )}
    >
      <button
        type="button"
        onClick={() => setExpanded((prev) => !prev)}
        aria-expanded={expanded}
        className="flex w-full cursor-pointer items-start justify-between gap-3 px-4 py-3.5 text-left transition-colors hover:bg-info-border/25 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-ring"
      >
        <div className="flex min-w-0 items-start gap-3">
          <span className="mt-0.5 flex size-7 shrink-0 items-center justify-center rounded-lg border border-info-border bg-white/80 text-info-accent shadow-xs">
            <ShieldAlert className="size-3.5" aria-hidden="true" />
          </span>
          <div className="min-w-0 space-y-0.5">
            <div className="flex flex-wrap items-center gap-2">
              <p className="text-[13px] font-semibold leading-snug">
                {copy.title}
              </p>
              <span className="rounded-full border border-info-border bg-white/80 px-2 py-px text-[10px] font-semibold uppercase tracking-[0.06em] text-info-foreground/90">
                {copy.badge}
              </span>
            </div>
            <p className="text-[12.5px] leading-relaxed text-info-foreground/90">
              {copy.summary}
            </p>
          </div>
        </div>

        <span className="mt-1 flex shrink-0 items-center gap-1 rounded-md border border-info-border bg-white/75 px-2 py-1 text-[11px] font-medium text-info-foreground">
          <span className="hidden sm:inline">{expanded ? "Hide" : "Details"}</span>
          <motion.span
            animate={{ rotate: expanded ? 180 : 0 }}
            transition={{ duration: 0.2, ease: MOTION_EASE }}
            className="inline-flex"
          >
            <ChevronDown className="size-3.5" aria-hidden="true" />
          </motion.span>
        </span>
      </button>

      <AnimatePresence initial={false}>
        {expanded && (
          <motion.div
            key="disclosure-details"
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.24, ease: MOTION_EASE }}
            className="overflow-hidden"
          >
            <div className="grid gap-2.5 border-t border-info-border/80 bg-white/45 px-4 py-3.5 sm:grid-cols-3">
              {DISCLOSURE_PRINCIPLES.map((item) => (
                <div
                  key={item.title}
                  className="rounded-lg border border-info-border/70 bg-white/90 px-3 py-2.5"
                >
                  <p className="text-[11.5px] font-semibold text-info-foreground">
                    {item.title}
                  </p>
                  <p className="mt-1 text-[11.5px] leading-relaxed text-info-foreground/80">
                    {item.detail}
                  </p>
                </div>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
