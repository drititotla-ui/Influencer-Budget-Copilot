import { useState } from "react";
import { AnimatePresence, motion } from "motion/react";
import { ChevronDown, FlaskConical, ShieldAlert } from "lucide-react";
import { MOTION_EASE } from "@/lib/motion";
import { cn } from "@/lib/utils";

export interface SyntheticDataNoticeProps {
  compact?: boolean;
  className?: string;
}

const DISCLOSURE_PRINCIPLES: readonly {
  readonly title: string;
  readonly detail: string;
}[] = [
  {
    title: "Synthetic dataset",
    detail: "Creator profiles and baseline attributes come from synthetic records, not scraped Instagram data.",
  },
  {
    title: "Estimated predictions",
    detail: "Future ML ROI and engagement scores are statistical estimates — never guaranteed campaign outcomes.",
  },
  {
    title: "Simulated results",
    detail: "Demo performance entries will carry explicit simulated labels whenever used to test reallocation.",
  },
] as const;

export function SyntheticDataNotice({
  compact = false,
  className,
}: SyntheticDataNoticeProps) {
  const [expanded, setExpanded] = useState(false);

  if (compact) {
    return (
      <div
        role="note"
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
              Synthetic Data Notice
            </p>
            <p className="text-[11px] leading-snug text-info-foreground/85">
              Estimates use synthetic records — never guaranteed outcomes.
            </p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div
      role="note"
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
                Synthetic-data disclosure
              </p>
              <span className="rounded-full border border-info-border bg-white/80 px-2 py-px text-[10px] font-semibold uppercase tracking-[0.06em] text-info-foreground/90">
                Placeholder · Issue #13
              </span>
            </div>
            <p className="text-[12.5px] leading-relaxed text-info-foreground/90">
              Upcoming predictions, creator metrics, and simulated results will be
              honestly labeled as synthetic — never guaranteed real-world outcomes.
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
