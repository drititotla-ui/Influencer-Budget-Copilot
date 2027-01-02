import { useState } from "react";
import { AnimatePresence, motion } from "motion/react";
import { ArrowRight } from "lucide-react";
import { Link } from "react-router-dom";
import { buttonVariants } from "@/components/ui/button";
import { WORKFLOW_ROUTES } from "@/config/navigation";
import { MOTION_EASE, NAV_INDICATOR_SPRING } from "@/lib/motion";
import { cn } from "@/lib/utils";

interface StepBlueprint {
  readonly summary: string;
  readonly inputLabel: string;
  readonly outputLabel: string;
  readonly contractNote: string;
}

const STEP_BLUEPRINTS: Record<string, StepBlueprint> = {
  "/": {
    summary:
      "Capture campaign objective, budget ceiling, target niches, creator tier preferences, and risk tolerance in one validated workspace.",
    inputLabel: "Campaign brief & caps",
    outputLabel: "Validated request payload",
    contractNote: "No database required — state persists in browser storage.",
  },
  "/recommendations": {
    summary:
      "Score eligible creators with ML predictions, filter against constraints, and attach transparent rationale grounded in creator features.",
    inputLabel: "Brief + synthetic dataset",
    outputLabel: "Ranked shortlist & explanations",
    contractNote: "POST /api/campaigns/analyze",
  },
  "/budget": {
    summary:
      "Solve constrained budget optimization via SciPy so spend never exceeds available funds while reserving unallocated buffer cleanly.",
    inputLabel: "Selected ranked creators",
    outputLabel: "Allocation & reserve split",
    contractNote: "POST /api/campaigns/optimize",
  },
  "/stages": {
    summary:
      "Split investment into Test (~20%), Expansion (~30%), and Scaling (~50%) tranches adapted to confidence and risk before releasing funds.",
    inputLabel: "Optimized plan + confidence",
    outputLabel: "Gated 3-stage rollout plan",
    contractNote: "Adaptive baseline — not blindly fixed splits.",
  },
  "/performance": {
    summary:
      "Log observed or clearly labeled simulated results, evaluate KPI variance, and reallocate only remaining unspent budget.",
    inputLabel: "Stage KPIs (spent locked)",
    outputLabel: "Gate decision & reallocation diff",
    contractNote: "POST /api/performance/evaluate & /api/budgets/reallocate",
  },
};

export function WorkflowPreviewStrip() {
  const [selectedPath, setSelectedPath] = useState<string>("/");
  const selectedRoute =
    WORKFLOW_ROUTES.find((route) => route.path === selectedPath) ??
    WORKFLOW_ROUTES[0];
  const blueprint = STEP_BLUEPRINTS[selectedRoute.path] ?? STEP_BLUEPRINTS["/"];

  return (
    <section
      aria-labelledby="workflow-preview-heading"
      className="rounded-2xl border border-lavender-border/80 bg-lavender p-5 shadow-(--shadow-elevated) sm:p-6"
    >
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
        <div>
          <p
            id="workflow-preview-heading"
            className="text-[11px] font-semibold uppercase tracking-[0.09em] text-primary"
          >
            Interactive Workflow Map
          </p>
          <p className="mt-0.5 text-[13px] text-muted-foreground">
            Select any stage to preview how data flows across the five routes.
          </p>
        </div>
        <span className="rounded-full border border-lavender-border bg-lavender/80 px-2.5 py-0.5 text-[11px] font-medium tabular-nums text-accent-foreground">
          5 connected steps
        </span>
      </div>

      {/* Horizontal selectable pipeline */}
      <div
        role="tablist"
        aria-label="Campaign workflow preview"
        className="grid gap-2 sm:grid-cols-2 lg:grid-cols-5"
      >
        {WORKFLOW_ROUTES.map((route) => {
          const Icon = route.icon;
          const isSelected = route.path === selectedPath;
          return (
            <button
              key={route.path}
              type="button"
              role="tab"
              aria-selected={isSelected}
              onClick={() => setSelectedPath(route.path)}
              className={cn(
                "group relative flex cursor-pointer items-center gap-2.5 rounded-xl border px-3 py-2.5 text-left transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                isSelected
                  ? "border-transparent text-foreground"
                  : "border-border/80 bg-card/70 text-muted-foreground hover:border-lavender-border hover:bg-lavender-muted/70 hover:text-foreground"
              )}
            >
              {isSelected && (
                <motion.span
                  layoutId="workflow-preview-pill"
                  transition={NAV_INDICATOR_SPRING}
                  aria-hidden="true"
                  className="absolute inset-0 rounded-xl border border-lavender-border bg-gradient-to-br from-lavender via-card to-lavender-muted shadow-[0_6px_16px_-8px_rgb(44_34_128/0.22)]"
                />
              )}
              <span
                className={cn(
                  "relative z-10 flex size-8 shrink-0 items-center justify-center rounded-lg border transition-transform duration-150 group-hover:scale-105",
                  isSelected
                    ? "hero-indigo-surface border-white/10 text-white shadow-xs"
                    : "border-border bg-card text-muted-foreground group-hover:text-primary"
                )}
              >
                <Icon className="size-3.5" aria-hidden="true" />
              </span>
              <div className="relative z-10 min-w-0">
                <p
                  className={cn(
                    "text-[10px] font-semibold uppercase tracking-[0.06em] tabular-nums",
                    isSelected ? "text-primary" : "text-muted-foreground/80"
                  )}
                >
                  Step {route.stepCode}
                </p>
                <p className="truncate text-[12.5px] font-semibold leading-tight">
                  {route.label}
                </p>
              </div>
            </button>
          );
        })}
      </div>

      {/* Animated step detail reveal */}
      <AnimatePresence mode="wait">
        <motion.div
          key={selectedRoute.path}
          role="tabpanel"
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -6 }}
          transition={{ duration: 0.2, ease: MOTION_EASE }}
          className="mt-4 flex flex-col justify-between gap-4 rounded-xl border border-border-subtle bg-gradient-to-r from-card via-lavender-muted/40 to-card p-4 sm:flex-row sm:items-center sm:p-5"
        >
          <div className="space-y-3">
            <div className="flex flex-wrap items-center gap-2">
              <span className="rounded bg-lavender px-1.5 py-0.5 text-[10.5px] font-semibold tabular-nums text-accent-foreground">
                {selectedRoute.stepCode}
              </span>
              <h3 className="text-[15px] font-semibold tracking-[-0.015em] text-foreground">
                {selectedRoute.label}
              </h3>
              <span className="text-xs text-muted-foreground">
                · {selectedRoute.plannedIssue}
              </span>
            </div>

            <p className="max-w-2xl text-[13px] leading-relaxed text-muted-foreground">
              {blueprint.summary}
            </p>

            <div className="flex flex-wrap items-center gap-x-4 gap-y-1.5 text-[11.5px]">
              <span className="text-muted-foreground">
                <strong className="font-semibold text-foreground/85">Input:</strong>{" "}
                {blueprint.inputLabel}
              </span>
              <span className="text-muted-foreground">
                <strong className="font-semibold text-foreground/85">Output:</strong>{" "}
                {blueprint.outputLabel}
              </span>
              <code className="rounded border border-border bg-background/80 px-1.5 py-0.5 font-mono text-[10.5px] text-muted-foreground">
                {blueprint.contractNote}
              </code>
            </div>
          </div>

          <Link
            to={selectedRoute.path}
            className={cn(
              buttonVariants({ variant: selectedRoute.path === "/" ? "outline" : "default", size: "sm" }),
              "group shrink-0 justify-center"
            )}
          >
            <span>
              {selectedRoute.path === "/"
                ? "Current page"
                : `Open ${selectedRoute.label}`}
            </span>
            {selectedRoute.path !== "/" && (
              <ArrowRight
                className="size-3.5 transition-transform duration-150 group-hover:translate-x-0.5"
                aria-hidden="true"
              />
            )}
          </Link>
        </motion.div>
      </AnimatePresence>
    </section>
  );
}
