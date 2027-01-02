import { Activity, ArrowRight, GitCompare, RefreshCw } from "lucide-react";
import { PageContainer } from "@/components/layout/PageContainer";
import { PlaceholderCard } from "@/components/layout/PlaceholderCard";
import { WorkspaceFrame } from "@/components/layout/WorkspaceFrame";

const FEEDBACK_LOOP: readonly string[] = [
  "Actual / Simulated Entry",
  "KPI Variance",
  "Gate Decision",
  "Remaining-Fund Shift",
] as const;

export function PerformancePage() {
  return (
    <PageContainer
      step={5}
      title="Performance & Reallocation"
      description="Record observed or clearly labeled simulated stage results, compare predicted versus actual KPIs, and review reallocation of remaining unspent funds."
      plannedIssue="Issue #37"
    >
      <WorkspaceFrame
        icon={Activity}
        label="Primary workspace · Evaluation & Reallocation"
        endpointTag="POST /api/performance/evaluate"
        title="Stage performance forms & reallocation charts will mount here"
        description="Observed or simulated KPI entry forms, variance comparisons, and remaining-fund reallocation diffs will connect to /api/performance/evaluate and /api/budgets/reallocate."
      >
        <div className="space-y-2">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <p className="text-[11px] font-semibold uppercase tracking-[0.08em] text-muted-foreground">
              Closed Feedback Loop
            </p>
            <span className="text-[11px] font-medium text-primary">
              Already-spent funds remain locked
            </span>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            {FEEDBACK_LOOP.map((step, index) => (
              <div key={step} className="flex items-center gap-2">
                <span className="rounded-lg border border-lavender-border/80 bg-lavender-muted px-3 py-1.5 text-xs font-medium text-foreground/85">
                  {step}
                </span>
                {index < FEEDBACK_LOOP.length - 1 && (
                  <ArrowRight className="size-3.5 text-primary/60" aria-hidden="true" />
                )}
              </div>
            ))}
          </div>
        </div>
      </WorkspaceFrame>

      <section aria-labelledby="perf-modules-heading" className="space-y-3">
        <div className="flex items-center justify-between gap-2">
          <h2
            id="perf-modules-heading"
            className="text-[11px] font-semibold uppercase tracking-[0.09em] text-muted-foreground"
          >
            Planned Modules
          </h2>
          <span className="text-[11.5px] text-muted-foreground">
            Click any card to inspect scope
          </span>
        </div>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <PlaceholderCard
            index={0}
            icon={Activity}
            title="Stage Results Entry"
            description="Validated input forms for actual or simulated spend, impressions, engagements, and conversions."
            tag="Issue #37"
            scopeDetail="Per-influencer inputs blocking negative numbers and overspend, plus an explicitly labeled simulated demo fill."
          />
          <PlaceholderCard
            index={1}
            icon={GitCompare}
            title="Predicted vs. Actual KPIs"
            description="Recharts comparison highlighting variance across efficiency, engagement, and estimated ROI."
            tag="Issue #38"
            scopeDetail="Clear side-by-side comparisons distinguishing synthetic estimates from entered or simulated actuals."
          />
          <PlaceholderCard
            index={2}
            icon={RefreshCw}
            title="Remaining-Fund Reallocation"
            description="Before-and-after allocation diff shifting only unspent capital while keeping spent funds locked."
            tag="Issue #38"
            scopeDetail="Displays allocation deltas, remaining-budget invariants, and rationale for every shifted dollar."
          />
        </div>
      </section>
    </PageContainer>
  );
}
