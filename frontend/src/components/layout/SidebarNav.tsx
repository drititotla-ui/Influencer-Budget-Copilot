import { motion } from "motion/react";
import { Check, X } from "lucide-react";
import { NavLink, useLocation } from "react-router-dom";
import { BrandMark } from "@/components/brand/BrandMark";
import { SyntheticDataNotice } from "@/components/layout/SyntheticDataNotice";
import { Button } from "@/components/ui/button";
import { WORKFLOW_ROUTES } from "@/config/navigation";
import { NAV_INDICATOR_SPRING, SPRING_GENTLE } from "@/lib/motion";
import { cn } from "@/lib/utils";

export interface SidebarNavProps {
  onNavigate?: () => void;
  showCloseButton?: boolean;
  onClose?: () => void;
  layoutIdPrefix?: string;
}

export function SidebarNav({
  onNavigate,
  showCloseButton = false,
  onClose,
  layoutIdPrefix = "desktop",
}: SidebarNavProps) {
  const location = useLocation();
  const activeIndex = Math.max(
    0,
    WORKFLOW_ROUTES.findIndex((route) => route.path === location.pathname)
  );
  const progressRatio = activeIndex / Math.max(1, WORKFLOW_ROUTES.length - 1);

  return (
    <div className="surface-glass flex h-full flex-col text-sidebar-foreground">
      {/* Brand Header */}
      <div className="flex h-14 shrink-0 items-center justify-between gap-2 border-b border-sidebar-border/80 px-4">
        <NavLink
          to="/"
          onClick={onNavigate}
          className="min-w-0 rounded-lg py-1 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
        >
          <BrandMark />
        </NavLink>

        {showCloseButton && (
          <Button
            variant="ghost"
            size="icon"
            onClick={onClose}
            aria-label="Close navigation menu"
            className="shrink-0"
          >
            <X className="size-4" />
          </Button>
        )}
      </div>

      {/* Connected Workflow Navigation */}
      <nav aria-label="Campaign workflow" className="flex-1 overflow-y-auto px-3 py-5">
        <div className="mb-3 flex items-center justify-between px-2.5">
          <p className="text-[10.5px] font-semibold uppercase tracking-[0.09em] text-muted-foreground">
            Planning Flow
          </p>
          <span className="rounded-full border border-lavender-border/70 bg-lavender/70 px-2 py-px text-[10px] font-semibold tabular-nums text-accent-foreground">
            {activeIndex + 1}/{WORKFLOW_ROUTES.length}
          </span>
        </div>

        <div className="relative">
          {/* Base hairline rail */}
          <span
            aria-hidden="true"
            className="pointer-events-none absolute top-6 bottom-6 left-[27px] w-[1.5px] rounded-full bg-border/85"
          />
          {/* Animated active-progress rail */}
          <motion.span
            aria-hidden="true"
            initial={false}
            animate={{ scaleY: progressRatio }}
            transition={SPRING_GENTLE}
            style={{ transformOrigin: "top" }}
            className="pointer-events-none absolute top-6 bottom-6 left-[27px] w-[1.5px] rounded-full bg-gradient-to-b from-primary/65 to-primary"
          />

          <ul className="relative space-y-1.5">
            {WORKFLOW_ROUTES.map((item, idx) => {
              const Icon = item.icon;
              const isCompleted = idx < activeIndex;
              return (
                <li key={item.path}>
                  <NavLink
                    to={item.path}
                    end={item.path === "/"}
                    onClick={onNavigate}
                    className={({ isActive }) =>
                      cn(
                        "group relative flex items-center gap-3 rounded-xl px-2.5 py-2.5 transition-colors duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                        isActive
                          ? "text-sidebar-accent-foreground"
                          : "text-sidebar-foreground/75 hover:bg-lavender-muted/85 hover:text-sidebar-foreground"
                      )
                    }
                  >
                    {({ isActive }) => (
                      <>
                        {isActive && (
                          <motion.span
                            layoutId={`${layoutIdPrefix}-sidebar-active-bg`}
                            transition={NAV_INDICATOR_SPRING}
                            aria-hidden="true"
                            className="absolute inset-0 rounded-xl border border-lavender-border bg-gradient-to-r from-lavender via-sidebar-accent to-card shadow-[0_6px_16px_-10px_rgb(44_34_128/0.28)]"
                          />
                        )}
                        {isActive && (
                          <motion.span
                            layoutId={`${layoutIdPrefix}-sidebar-active-rail`}
                            transition={NAV_INDICATOR_SPRING}
                            aria-hidden="true"
                            className="absolute inset-y-2.5 left-0 w-[3px] rounded-full bg-sidebar-primary"
                          />
                        )}

                        <span
                          className={cn(
                            "relative z-10 flex size-8 shrink-0 items-center justify-center rounded-lg border transition-all duration-150 group-hover:scale-105",
                            isActive
                              ? "hero-indigo-surface border-white/10 text-white shadow-[0_4px_10px_-3px_rgb(44_34_128/0.38)]"
                              : isCompleted
                                ? "border-lavender-border bg-lavender text-primary"
                                : "border-border/90 bg-card text-muted-foreground group-hover:border-lavender-border group-hover:text-primary"
                          )}
                        >
                          {isCompleted ? (
                            <Check className="size-3.5" aria-hidden="true" />
                          ) : (
                            <Icon className="size-3.5" aria-hidden="true" />
                          )}
                        </span>

                        <div className="relative z-10 min-w-0 flex-1">
                          <div className="flex items-center justify-between gap-2">
                            <span
                              className={cn(
                                "truncate text-[13.5px] leading-tight tracking-[-0.01em]",
                                isActive ? "font-semibold text-foreground" : "font-medium"
                              )}
                            >
                              {item.label}
                            </span>
                            <span
                              className={cn(
                                "shrink-0 rounded px-1 py-0.5 text-[10px] font-semibold leading-none tabular-nums",
                                isActive
                                  ? "bg-card text-primary shadow-2xs"
                                  : isCompleted
                                    ? "text-primary/75"
                                    : "text-muted-foreground/75 group-hover:text-muted-foreground"
                              )}
                            >
                              {item.stepCode}
                            </span>
                          </div>
                          <p
                            className={cn(
                              "mt-0.5 truncate text-[11.5px] leading-tight",
                              isActive
                                ? "text-sidebar-accent-foreground/85"
                                : "text-muted-foreground"
                            )}
                          >
                            {item.shortDescription}
                          </p>
                        </div>
                      </>
                    )}
                  </NavLink>
                </li>
              );
            })}
          </ul>
        </div>
      </nav>

      {/* Footer Disclosure & Workspace Version */}
      <div className="shrink-0 space-y-2.5 border-t border-sidebar-border/80 bg-background/40 p-3">
        <SyntheticDataNotice compact />
        <div className="flex items-center justify-between px-1 text-[11px] text-muted-foreground/85">
          <span className="font-medium">MVP Shell</span>
          <span className="tabular-nums">Issue #12</span>
        </div>
      </div>
    </div>
  );
}
