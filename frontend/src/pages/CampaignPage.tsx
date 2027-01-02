import { ArrowRight, ClipboardList, Layers, ShieldCheck, Target } from "lucide-react";
import { motion } from "motion/react";
import { Link } from "react-router-dom";
import { PageContainer } from "@/components/layout/PageContainer";
import { PlaceholderCard } from "@/components/layout/PlaceholderCard";
import { WorkflowPreviewStrip } from "@/components/layout/WorkflowPreviewStrip";
import { WorkspaceFrame } from "@/components/layout/WorkspaceFrame";
import { Badge } from "@/components/ui/badge";
import { buttonVariants } from "@/components/ui/button";
import { MOTION_EASE } from "@/lib/motion";
import { cn } from "@/lib/utils";

export function CampaignPage() {
  return (
    <PageContainer
      step={1}
      title="Campaign Brief"
      description="Define campaign goals, total budget, target niches, audience tier preferences, duration, and spend caps before generating influencer recommendations."
      plannedIssue="Issue #14"
      showStandardHeader={false}
    >
      {/* Editorial Campaign Workspace Hero */}
      <motion.section
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.34, ease: MOTION_EASE }}
        className="hero-indigo-surface relative overflow-hidden rounded-2xl border border-white/10 px-6 py-7 text-white shadow-[0_24px_48px_-22px_rgb(36_26_110/0.46)] sm:px-8 sm:py-9"
      >
        {/* Abstract geometric accent rings */}
        <svg
          aria-hidden="true"
          viewBox="0 0 420 260"
          fill="none"
          className="pointer-events-none absolute -top-10 -right-12 h-[280px] w-[420px] opacity-30"
        >
          <circle cx="300" cy="120" r="95" stroke="white" strokeWidth="1" strokeDasharray="4 6" />
          <circle cx="300" cy="120" r="140" stroke="#ddd6fe" strokeWidth="0.9" opacity="0.7" />
          <circle cx="300" cy="120" r="185" stroke="white" strokeWidth="0.7" opacity="0.4" />
          <rect x="242" y="102" width="22" height="58" rx="6" fill="white" fillOpacity="0.14" />
          <rect x="276" y="76" width="22" height="84" rx="6" fill="white" fillOpacity="0.22" />
          <rect x="310" y="48" width="22" height="112" rx="6" fill="#ddd6fe" fillOpacity="0.34" />
        </svg>

        <div className="relative z-10 flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
          <div className="max-w-2xl space-y-3.5">
            <div className="flex flex-wrap items-center gap-2">
              <Badge variant="glass" className="tabular-nums">
                Step 01 · Campaign Setup
              </Badge>
              <Badge variant="glass">Issue #12 Shell</Badge>
            </div>

            <h1 className="text-[28px] font-semibold leading-[1.12] tracking-[-0.032em] text-white sm:text-[36px]">
              Plan every influencer dollar with evidence-gated precision.
            </h1>
            <p className="max-w-xl text-[14px] leading-relaxed text-white/80 sm:text-[15px]">
              Start with a validated campaign brief, shortlist ML-scored creators,
              optimize spend under hard constraints, and release budget across
              adaptive stages — all backed by transparent estimates.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2.5 lg:shrink-0">
            <Link
              to="/recommendations"
              className={cn(buttonVariants({ variant: "hero", size: "lg" }), "group")}
            >
              <span>Explore workflow</span>
              <ArrowRight
                className="size-4 transition-transform duration-150 group-hover:translate-x-0.5"
                aria-hidden="true"
              />
            </Link>
            <Link
              to="/stages"
              className={cn(buttonVariants({ variant: "heroGhost", size: "lg" }))}
            >
              <Layers className="size-4" aria-hidden="true" />
              <span>20 / 30 / 50 model</span>
            </Link>
          </div>
        </div>
      </motion.section>

      {/* Interactive Five-Step Workflow Map */}
      <WorkflowPreviewStrip />

      {/* Primary Workspace Canvas */}
      <WorkspaceFrame
        icon={ClipboardList}
        label="Primary workspace · Brief Form"
        endpointTag="POST /api/campaigns/analyze"
        title="Campaign configuration form will mount here"
        description="Once Issue #14 and Issue #15 land, this frame hosts the validated brief form (goals, budget ceiling, target niches, creator tiers, and spend bounds) without requiring a database."
      />

      {/* Dimensional Expandable Module Cards */}
      <section aria-labelledby="campaign-modules-heading" className="space-y-3">
        <div className="flex items-center justify-between gap-2">
          <h2
            id="campaign-modules-heading"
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
            icon={ClipboardList}
            title="Campaign Inputs"
            description="Structured brief form capturing campaign name, goal, target niches, duration, and risk tolerance."
            tag="Issue #14"
            scopeDetail="Controlled form inputs aligned with docs/api_contract.md request fields, including sensible defaults for rapid evaluation."
          />
          <PlaceholderCard
            index={1}
            icon={ShieldCheck}
            title="Budget Guardrails"
            description="Client-side validation enforcing positive budgets, feasible per-influencer bounds, and required fields."
            tag="Issue #15"
            scopeDetail="Pure TypeScript validation helpers blocking zero/negative budgets and inverted min/max caps with calm inline guidance."
          />
          <PlaceholderCard
            index={2}
            icon={Target}
            title="Client Workflow State"
            description="Browser-persisted campaign context shared across all steps without requiring a database."
            tag="Issue #16"
            scopeDetail="React Context + localStorage persistence with automatic invalidation of downstream allocations when the brief changes."
          />
        </div>
      </section>
    </PageContainer>
  );
}
