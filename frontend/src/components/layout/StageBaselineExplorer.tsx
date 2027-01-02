import { useState } from "react";
import { AnimatePresence, motion } from "motion/react";
import { MOTION_EASE, NAV_INDICATOR_SPRING } from "@/lib/motion";
import { cn } from "@/lib/utils";

interface StageBaseline {
  readonly id: "test" | "expansion" | "scaling";
  readonly code: string;
  readonly name: string;
  readonly sharePct: number;
  readonly baselineLabel: string;
  readonly purpose: string;
  readonly gateRule: string;
  readonly barClass: string;
}

const STAGE_BASELINES: readonly StageBaseline[] = [
  {
    id: "test",
    code: "Stage 1",
    name: "Test",
    sharePct: 20,
    baselineLabel: "~20% baseline",
    purpose:
      "Validate creator fit, audience resonance, and baseline efficiency signals using controlled initial spend.",
    gateRule: "Requires observed performance check before releasing Expansion funds.",
    barClass: "bg-[oklch(0.68_0.12_282)]",
  },
  {
    id: "expansion",
    code: "Stage 2",
    name: "Expansion",
    sharePct: 30,
    baselineLabel: "~30% baseline",
    purpose:
      "Expand allocation across creators clearing Stage 1 validation benchmarks while holding reserve protection.",
    gateRule: "Advance / Hold / Pause decision computed from Stage 1 vs. prediction variance.",
    barClass: "bg-[oklch(0.51_0.165_278)]",
  },
  {
    id: "scaling",
    code: "Stage 3",
    name: "Scaling",
    sharePct: 50,
    baselineLabel: "~50% baseline",
    purpose:
      "Concentrate remaining budget in proven performers after two checkpoints confirm sustainable efficiency.",
    gateRule: "Uses remaining unspent funds only — already-spent dollars remain locked.",
    barClass: "bg-[oklch(0.35_0.175_276)]",
  },
] as const;

export function StageBaselineExplorer() {
  const [activeId, setActiveId] = useState<StageBaseline["id"]>("test");
  const activeStage =
    STAGE_BASELINES.find((stage) => stage.id === activeId) ?? STAGE_BASELINES[0];

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <p className="text-[11px] font-semibold uppercase tracking-[0.08em] text-muted-foreground">
          Interactive Adaptive Baseline Model
        </p>
        <span className="text-[11px] text-muted-foreground">
          Conceptual proportions only — adapts to evidence in backend logic
        </span>
      </div>

      {/* Animated proportional baseline bar */}
      <div
        role="group"
        aria-label="Conceptual three-stage investment baseline"
        className="flex h-3 w-full overflow-hidden rounded-full bg-lavender p-0.5 shadow-inner"
      >
        {STAGE_BASELINES.map((stage) => {
          const isSelected = stage.id === activeId;
          return (
            <motion.button
              key={stage.id}
              type="button"
              onClick={() => setActiveId(stage.id)}
              aria-label={`Inspect ${stage.code} ${stage.name} (${stage.baselineLabel})`}
              animate={{
                opacity: isSelected ? 1 : 0.42,
              }}
              whileHover={{ opacity: isSelected ? 1 : 0.78 }}
              transition={{ duration: 0.18 }}
              style={{ width: `${stage.sharePct}%` }}
              className={cn(
                "h-full cursor-pointer first:rounded-l-full last:rounded-r-full focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                stage.barClass
              )}
            />
          );
        })}
      </div>

      {/* Interactive stage tabs */}
      <div className="grid gap-3 md:grid-cols-3">
        {STAGE_BASELINES.map((stage) => {
          const isSelected = stage.id === activeId;
          return (
            <button
              key={stage.id}
              type="button"
              onClick={() => setActiveId(stage.id)}
              aria-pressed={isSelected}
              className={cn(
                "relative cursor-pointer rounded-xl border px-4 py-3.5 text-left transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                isSelected
                  ? "border-transparent"
                  : "border-border bg-card/80 hover:border-lavender-border hover:bg-lavender-muted/70"
              )}
            >
              {isSelected && (
                <motion.span
                  layoutId="stage-baseline-active"
                  transition={NAV_INDICATOR_SPRING}
                  aria-hidden="true"
                  className="absolute inset-0 rounded-xl border border-lavender-border bg-gradient-to-br from-lavender via-card to-lavender-muted shadow-[0_8px_20px_-10px_rgb(44_34_128/0.22)]"
                />
              )}
              <div className="relative z-10">
                <div className="flex items-center justify-between gap-2">
                  <span className="text-[11px] font-semibold uppercase tracking-[0.06em] text-primary">
                    {stage.code}
                  </span>
                  <span className="text-[11px] font-semibold tabular-nums text-accent-foreground">
                    {stage.baselineLabel}
                  </span>
                </div>
                <p className="mt-1 text-sm font-semibold text-foreground">
                  {stage.name}
                </p>
                <p className="mt-1 text-xs leading-relaxed text-muted-foreground">
                  {stage.purpose}
                </p>
              </div>
            </button>
          );
        })}
      </div>

      <AnimatePresence mode="wait">
        <motion.div
          key={activeStage.id}
          initial={{ opacity: 0, y: 6 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -4 }}
          transition={{ duration: 0.18, ease: MOTION_EASE }}
          className="rounded-lg border border-info-border bg-info px-4 py-3 text-[12.5px] leading-relaxed text-info-foreground"
        >
          <span className="font-semibold text-primary">
            {activeStage.code} ({activeStage.name}) Gate Principle:
          </span>{" "}
          {activeStage.gateRule}
        </motion.div>
      </AnimatePresence>
    </div>
  );
}
