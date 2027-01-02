import { BarChart3, Lock, PieChart, ShieldCheck } from "lucide-react";
import { PageContainer } from "@/components/layout/PageContainer";
import { PlaceholderCard } from "@/components/layout/PlaceholderCard";
import { WorkspaceFrame } from "@/components/layout/WorkspaceFrame";

export function BudgetPlanPage() {
  return (
    <PageContainer
      step={3}
      title="Budget Plan"
      description="Inspect the constrained budget allocation returned by the optimization service and verify spend ceilings, per-creator caps, and unallocated reserve."
      plannedIssue="Issue #34"
    >
      <WorkspaceFrame
        icon={PieChart}
        label="Primary workspace · Optimization Output"
        endpointTag="POST /api/campaigns/optimize"
        title="Optimized budget allocation & Recharts views will mount here"
        description="Constrained SciPy solver outputs, spend-share visualizations, and reserve reconciliation will render here once Issues #34–#35 integrate."
      >
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-info-border bg-info px-4 py-3">
          <div className="flex items-center gap-2 text-xs font-semibold text-info-foreground">
            <Lock className="size-3.5 text-info-accent" aria-hidden="true" />
            <span>Hard Budget Invariant</span>
          </div>
          <code className="font-mono text-xs font-medium text-info-foreground">
            total_allocated + unallocated_reserve &lt;= total_budget
          </code>
        </div>
      </WorkspaceFrame>

      <section aria-labelledby="budget-modules-heading" className="space-y-3">
        <div className="flex items-center justify-between gap-2">
          <h2
            id="budget-modules-heading"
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
            icon={ShieldCheck}
            title="Allocation Summary"
            description="Summary view reconciling total budget, allocated spend, unallocated reserve, and constraint status."
            tag="Issue #34"
            scopeDetail="KPI strip paired with solver status and constraint badges plus calm guidance whenever a budget is infeasible."
          />
          <PlaceholderCard
            index={1}
            icon={PieChart}
            title="Spend Distribution"
            description="Interactive Recharts breakdown of allocated budget share across selected influencers."
            tag="Issue #35"
            scopeDetail="Responsive bar/pie visualizations using consistent palette tokens and exact formatted hover tooltips."
          />
          <PlaceholderCard
            index={2}
            icon={BarChart3}
            title="Estimated Return View"
            description="Cost-versus-expected-return comparison chart clearly labeled as synthetic model estimates."
            tag="Issue #35"
            scopeDetail="Side-by-side comparison surfacing efficiency differences without implying guaranteed outcomes."
          />
        </div>
      </section>
    </PageContainer>
  );
}
