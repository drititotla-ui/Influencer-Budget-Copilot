import { CheckCircle2, Layers, Scale } from "lucide-react";
import { PageContainer } from "@/components/layout/PageContainer";
import { PlaceholderCard } from "@/components/layout/PlaceholderCard";
import { StageBaselineExplorer } from "@/components/layout/StageBaselineExplorer";
import { WorkspaceFrame } from "@/components/layout/WorkspaceFrame";

export function StagedInvestmentPage() {
  return (
    <PageContainer
      step={4}
      title="Staged Investment"
      description="Track the adaptive three-stage investment plan anchored around a ~20% Test, 30% Expansion, and 50% Scaling baseline adjusted to prediction confidence and risk tolerance."
      plannedIssue="Issue #36"
    >
      <WorkspaceFrame
        icon={Layers}
        label="Framework Overview · Adaptive Staged Allocation"
        endpointTag="POST /api/campaigns/optimize"
        title="Evidence-gated rollout timeline will mount here"
        description="Dynamic stage splits, confidence rationales, and Advance / Hold / Pause gate statuses will populate once backend optimization connects."
      >
        <StageBaselineExplorer />
      </WorkspaceFrame>

      <section aria-labelledby="stage-modules-heading" className="space-y-3">
        <div className="flex items-center justify-between gap-2">
          <h2
            id="stage-modules-heading"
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
            icon={Layers}
            title="Stage Tranche Timeline"
            description="Visual timeline separating Test, Expansion, and Scaling capital commitments and remaining funds."
            tag="Issue #36"
            scopeDetail="Per-stage allocation breakdown with Recharts progress visualization reconciling back to total allocated funds."
          />
          <PlaceholderCard
            index={1}
            icon={Scale}
            title="Adaptive Sizing Rationale"
            description="Explanation of why stage shares shifted from the baseline split based on campaign evidence."
            tag="Issue #36"
            scopeDetail="Surfaces backend rationale showing how risk tolerance, pool diversity, and confidence adjust the ~20/30/50 split."
          />
          <PlaceholderCard
            index={2}
            icon={CheckCircle2}
            title="Gate Decision Status"
            description="Evidence criteria and Advance, Hold, or Pause gate indicators controlling subsequent releases."
            tag="Issue #36"
            scopeDetail="Color-coded gate badges driven strictly by /api/performance/evaluate decisions — never blind auto-scaling."
          />
        </div>
      </section>
    </PageContainer>
  );
}
