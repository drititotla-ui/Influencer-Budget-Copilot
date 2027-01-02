import { useState } from "react";
import { AnimatePresence, motion } from "motion/react";
import { ChevronDown, type LucideIcon } from "lucide-react";
import { InteractiveCard } from "@/components/motion/InteractiveCard";
import { Badge } from "@/components/ui/badge";
import { CARD_STAGGER_DELAY, MOTION_EASE } from "@/lib/motion";

export interface PlaceholderCardProps {
  icon: LucideIcon;
  title: string;
  description: string;
  tag: string;
  scopeDetail?: string;
  index?: number;
}

export function PlaceholderCard({
  icon: Icon,
  title,
  description,
  tag,
  scopeDetail,
  index = 0,
}: PlaceholderCardProps) {
  const [expanded, setExpanded] = useState(false);

  return (
    <InteractiveCard
      delay={0.05 + index * CARD_STAGGER_DELAY}
      className="group h-full"
    >
      <div className="flex h-full flex-col">
        <button
          type="button"
          onClick={() => scopeDetail && setExpanded((prev) => !prev)}
          aria-expanded={scopeDetail ? expanded : undefined}
          className={
            scopeDetail
              ? "flex h-full w-full cursor-pointer flex-col p-5 text-left focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-ring"
              : "flex h-full w-full flex-col p-5 text-left"
          }
        >
          <div className="mb-3.5 flex items-center justify-between gap-2">
            <span className="flex size-10 items-center justify-center rounded-xl border border-border bg-gradient-to-br from-card to-lavender-muted text-muted-foreground shadow-[0_1px_2px_0_rgb(24_20_52/0.04)] transition-all duration-200 group-hover:scale-105 group-hover:border-lavender-border group-hover:from-lavender group-hover:to-lavender-strong/60 group-hover:text-primary">
              <Icon className="size-[18px]" aria-hidden="true" />
            </span>
            <Badge variant="lavender" className="tabular-nums">
              {tag}
            </Badge>
          </div>

          <h3 className="text-[15px] font-semibold leading-snug tracking-[-0.015em] text-foreground transition-colors group-hover:text-primary">
            {title}
          </h3>
          <p className="mt-1.5 flex-1 text-[13.5px] leading-relaxed text-muted-foreground">
            {description}
          </p>

          {scopeDetail && (
            <div className="mt-4 flex items-center justify-between border-t border-border-subtle pt-3 text-[11.5px] font-medium text-muted-foreground transition-colors group-hover:text-primary">
              <span>{expanded ? "Hide planned scope" : "View planned scope"}</span>
              <motion.span
                animate={{ rotate: expanded ? 180 : 0 }}
                transition={{ duration: 0.2, ease: MOTION_EASE }}
                className="inline-flex"
              >
                <ChevronDown className="size-3.5" aria-hidden="true" />
              </motion.span>
            </div>
          )}
        </button>

        <AnimatePresence initial={false}>
          {scopeDetail && expanded && (
            <motion.div
              key="scope-detail"
              initial={{ height: 0, opacity: 0 }}
              animate={{ height: "auto", opacity: 1 }}
              exit={{ height: 0, opacity: 0 }}
              transition={{ duration: 0.22, ease: MOTION_EASE }}
              className="overflow-hidden"
            >
              <div className="border-t border-lavender-border/60 bg-lavender-muted/70 px-5 py-3.5 text-[12.5px] leading-relaxed text-foreground/80">
                <p className="mb-1 text-[10.5px] font-semibold uppercase tracking-[0.08em] text-primary">
                  Upcoming Deliverable
                </p>
                <p>{scopeDetail}</p>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </InteractiveCard>
  );
}
