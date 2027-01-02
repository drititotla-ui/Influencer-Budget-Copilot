import { motion } from "motion/react";
import { cn } from "@/lib/utils";

export interface BrandMarkProps {
  compact?: boolean;
  className?: string;
}

/**
 * Custom geometric logo mark representing three ascending, evidence-gated
 * investment stages (Test -> Expansion -> Scaling) with hover animation.
 */
export function BrandMark({ compact = false, className }: BrandMarkProps) {
  return (
    <motion.div
      whileHover="hover"
      whileTap={{ scale: 0.98 }}
      className={cn("group flex min-w-0 items-center gap-2.5", className)}
    >
      <span
        aria-hidden="true"
        className={cn(
          "hero-indigo-surface relative flex shrink-0 items-center justify-center overflow-hidden rounded-[10px] text-primary-foreground shadow-(--shadow-mark) ring-1 ring-white/15",
          compact ? "size-7" : "size-9"
        )}
      >
        <svg
          viewBox="0 0 24 24"
          fill="none"
          className={compact ? "size-4" : "size-[19px]"}
          xmlns="http://www.w3.org/2000/svg"
        >
          <motion.rect
            x="4.5"
            y="13.5"
            width="3.5"
            height="6"
            rx="1.2"
            fill="currentColor"
            opacity="0.62"
            variants={{ hover: { y: -1, transition: { duration: 0.2 } } }}
          />
          <motion.rect
            x="10.25"
            y="9.5"
            width="3.5"
            height="10"
            rx="1.2"
            fill="currentColor"
            opacity="0.82"
            variants={{ hover: { y: -1.4, transition: { duration: 0.2, delay: 0.04 } } }}
          />
          <motion.rect
            x="16"
            y="5"
            width="3.5"
            height="14.5"
            rx="1.2"
            fill="currentColor"
            variants={{ hover: { y: -1.8, transition: { duration: 0.2, delay: 0.08 } } }}
          />
          <motion.circle
            cx="6.25"
            cy="9.8"
            r="1.35"
            fill="#ddd6fe"
            variants={{ hover: { scale: 1.25, transition: { duration: 0.2 } } }}
          />
        </svg>
      </span>

      <div className="min-w-0">
        <div className="flex items-center gap-1.5">
          <span
            className={cn(
              "truncate font-semibold leading-none tracking-[-0.025em] text-foreground transition-colors group-hover:text-primary",
              compact ? "text-[13.5px]" : "text-[14.5px]"
            )}
          >
            Budget Copilot
          </span>
          {!compact && (
            <span className="inline-flex items-center rounded border border-lavender-border bg-lavender px-1.5 py-[1px] text-[9px] font-semibold uppercase tracking-[0.07em] text-accent-foreground">
              AI
            </span>
          )}
        </div>
        {!compact && (
          <p className="mt-1 truncate text-[11px] font-medium leading-none text-muted-foreground">
            Influencer Intelligence
          </p>
        )}
      </div>
    </motion.div>
  );
}
