import { AnimatePresence, motion } from "motion/react";
import { ChevronRight, FlaskConical, Menu } from "lucide-react";
import { Link } from "react-router-dom";
import { BrandMark } from "@/components/brand/BrandMark";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { WORKFLOW_ROUTES } from "@/config/navigation";
import { MOTION_EASE, NAV_INDICATOR_SPRING } from "@/lib/motion";
import { cn } from "@/lib/utils";
import type { WorkflowRouteItem } from "@/types/navigation";

export interface AppHeaderProps {
  currentRoute: WorkflowRouteItem;
  onOpenMobileMenu: () => void;
}

export function AppHeader({ currentRoute, onOpenMobileMenu }: AppHeaderProps) {
  return (
    <header className="surface-glass sticky top-0 z-20 flex h-14 shrink-0 items-center justify-between gap-4 border-b border-border/85 px-4 sm:px-6 lg:px-8">
      {/* Left: Mobile Trigger / Desktop Animated Breadcrumb */}
      <div className="flex min-w-0 items-center gap-3">
        <Button
          variant="ghost"
          size="icon"
          onClick={onOpenMobileMenu}
          aria-label="Open navigation menu"
          className="lg:hidden"
        >
          <Menu className="size-4.5" />
        </Button>

        <div className="lg:hidden">
          <BrandMark compact />
        </div>

        <nav
          aria-label="Breadcrumb"
          className="hidden min-w-0 items-center gap-1.5 text-[13px] lg:flex"
        >
          <Link
            to="/"
            className="font-medium text-muted-foreground transition-colors hover:text-primary"
          >
            Workflow
          </Link>
          <ChevronRight
            className="size-3.5 shrink-0 text-muted-foreground/55"
            aria-hidden="true"
          />
          <AnimatePresence mode="wait">
            <motion.div
              key={currentRoute.path}
              initial={{ opacity: 0, y: 4 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -4 }}
              transition={{ duration: 0.16, ease: MOTION_EASE }}
              className="flex min-w-0 items-center gap-2"
            >
              <span className="rounded bg-lavender px-1.5 py-0.5 text-[11px] font-semibold tabular-nums text-accent-foreground">
                {currentRoute.stepCode}
              </span>
              <span className="truncate font-semibold tracking-[-0.01em] text-foreground">
                {currentRoute.label}
              </span>
              <span className="mx-0.5 text-border" aria-hidden="true">
                ·
              </span>
              <span className="truncate text-xs text-muted-foreground">
                {currentRoute.eyebrow}
              </span>
            </motion.div>
          </AnimatePresence>
        </nav>
      </div>

      {/* Right: Interactive Step Switcher Dots & Disclosure Badge */}
      <div className="flex shrink-0 items-center gap-3.5">
        <div
          role="navigation"
          aria-label="Jump to workflow step"
          className="hidden items-center gap-1.5 sm:flex"
        >
          {WORKFLOW_ROUTES.map((step) => {
            const isActive = step.step === currentRoute.step;
            const isCompleted = step.step < currentRoute.step;
            return (
              <Link
                key={step.path}
                to={step.path}
                title={`Step ${step.stepCode}: ${step.label}`}
                aria-label={`Go to step ${step.step}: ${step.label}`}
                aria-current={isActive ? "step" : undefined}
                className="group relative flex h-5 items-center justify-center px-0.5 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring rounded-full"
              >
                <motion.span
                  layout
                  transition={NAV_INDICATOR_SPRING}
                  className={cn(
                    "block h-1.5 rounded-full transition-colors",
                    isActive
                      ? "w-6 bg-primary"
                      : isCompleted
                        ? "w-2 bg-primary/45 group-hover:bg-primary/75"
                        : "w-2 bg-border group-hover:bg-lavender-border"
                  )}
                />
              </Link>
            );
          })}
        </div>

        <span className="hidden h-4 w-px bg-border sm:block" aria-hidden="true" />

        <Badge variant="info" className="hidden sm:inline-flex">
          <FlaskConical className="size-3 text-info-accent" aria-hidden="true" />
          Synthetic data
        </Badge>
        <Badge variant="info" className="sm:hidden">
          <FlaskConical className="size-3 text-info-accent" aria-hidden="true" />
          Synthetic
        </Badge>
      </div>
    </header>
  );
}
