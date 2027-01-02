import { ArrowRight, Filter, MessageSquareText, Users } from "lucide-react";
import { PageContainer } from "@/components/layout/PageContainer";
import { PlaceholderCard } from "@/components/layout/PlaceholderCard";
import { WorkspaceFrame } from "@/components/layout/WorkspaceFrame";

const PIPELINE_STAGES: readonly string[] = [
  "Synthetic Pool",
  "Eligibility Filter",
  "Goal-Aware Ranking",
  "Rationale Output",
] as const;

export function RecommendationsPage() {
  return (
    <PageContainer
      step={2}
      title="Recommendations"
      description="Review ML-scored influencer candidates filtered by eligibility constraints, ranked for your campaign goal, and paired with data-grounded explanations."
      plannedIssue="Issue #32"
    >
      <WorkspaceFrame
        icon={Users}
        label="Primary workspace · Ranked Shortlist"
        endpointTag="POST /api/campaigns/analyze"
        title="Influencer recommendations table will mount here"
        description="Eligible candidates, interactive filter controls, and transparent explanation cards will connect to the FastAPI analysis router during integration (Issue #39)."
      >
        <div className="space-y-2">
          <p className="text-[11px] font-semibold uppercase tracking-[0.08em] text-muted-foreground">
            Conceptual Scoring Pipeline
          </p>
          <div className="flex flex-wrap items-center gap-2">
            {PIPELINE_STAGES.map((stage, index) => (
              <div key={stage} className="flex items-center gap-2">
                <span className="rounded-lg border border-lavender-border/80 bg-lavender-muted px-3 py-1.5 text-xs font-medium text-foreground/85">
                  {stage}
                </span>
                {index < PIPELINE_STAGES.length - 1 && (
                  <ArrowRight className="size-3.5 text-primary/60" aria-hidden="true" />
                )}
              </div>
            ))}
          </div>
        </div>
      </WorkspaceFrame>

      <section aria-labelledby="rec-modules-heading" className="space-y-3">
        <div className="flex items-center justify-between gap-2">
          <h2
            id="rec-modules-heading"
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
            icon={Users}
            title="Candidate Shortlist Table"
            description="Sortable summary table of eligible influencers with estimated reach, engagement, and ROI fields."
            tag="Issue #32"
            scopeDetail="Responsive data table with consistent currency/percentage formatting, empty-filter recovery, and clear synthetic qualifiers."
          />
          <PlaceholderCard
            index={1}
            icon={Filter}
            title="Interactive Filters"
            description="Narrow recommendations by niche, tier, and maximum estimated collaboration cost."
            tag="Issue #32"
            scopeDetail="Instant client-side narrowing of returned shortlist rows without redundant backend calls."
          />
          <PlaceholderCard
            index={2}
            icon={MessageSquareText}
            title="Explanation Cards"
            description="Expandable rationale cards highlighting key score drivers, efficiency signals, and caveats."
            tag="Issue #33"
            scopeDetail="Deterministic, data-grounded explanation bullets and sub-score breakdowns surfaced from backend responses."
          />
        </div>
      </section>
    </PageContainer>
  );
}
