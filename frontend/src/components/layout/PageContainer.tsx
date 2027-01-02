import type { ReactNode } from "react";
import { ArrowLeft, ArrowRight, RotateCcw } from "lucide-react";
import { Link } from "react-router-dom";
import {
  type DisclosureVariant,
  SyntheticDataNotice,
} from "@/components/layout/SyntheticDataNotice";
import { Badge } from "@/components/ui/badge";
import { buttonVariants } from "@/components/ui/button";
import { WORKFLOW_ROUTES } from "@/config/navigation";
import { cn } from "@/lib/utils";

const STEP_DISCLOSURE_VARIANT: Record<number, DisclosureVariant> = {
  1: "dataset",
  2: "predictions",
  3: "optimization",
  4: "staged",
  5: "simulated",
};

export interface PageContainerProps {
  step: number;
  title: string;
  description: string;
  plannedIssue: string;
  disclosureVariant?: DisclosureVariant;
  showStandardHeader?: boolean;
  children: ReactNode;
}

export function PageContainer({
  step,
  title,
  description,
  plannedIssue,
  disclosureVariant,
  showStandardHeader = true,
  children,
}: PageContainerProps) {
  const resolvedDisclosureVariant: DisclosureVariant =
    disclosureVariant ?? STEP_DISCLOSURE_VARIANT[step] ?? "dataset";
  const currentIndex = WORKFLOW_ROUTES.findIndex((item) => item.step === step);
  const currentRoute = currentIndex >= 0 ? WORKFLOW_ROUTES[currentIndex] : null;
  const previousRoute = currentIndex > 0 ? WORKFLOW_ROUTES[currentIndex - 1] : null;
  const nextRoute =
    currentIndex >= 0 && currentIndex < WORKFLOW_ROUTES.length - 1
      ? WORKFLOW_ROUTES[currentIndex + 1]
      : null;

  return (
    <div className="space-y-7">
      {showStandardHeader && (
        <div className="space-y-3.5 border-b border-border/80 pb-6">
          <div className="flex flex-wrap items-center justify-between gap-2.5">
            <p className="flex items-center gap-2 text-[11px] font-semibold uppercase tracking-[0.09em] text-primary">
              <span className="tabular-nums">
                Step {String(step).padStart(2, "0")}
              </span>
              <span aria-hidden="true" className="text-lavender-border">
                /
              </span>
              <span className="text-muted-foreground">
                {currentRoute?.eyebrow ?? "Workflow"}
              </span>
            </p>
            <Badge variant="lavender">Workspace shell · {plannedIssue}</Badge>
          </div>

          <div className="space-y-2">
            <h1 className="text-[28px] font-semibold leading-[1.15] tracking-[-0.03em] text-foreground sm:text-[34px]">
              {title}
            </h1>
            <p className="max-w-2xl text-[14.5px] leading-relaxed text-muted-foreground">
              {description}
            </p>
          </div>
        </div>
      )}

      {/* Contextual Synthetic & Simulated Data Disclosure */}
      <SyntheticDataNotice variant={resolvedDisclosureVariant} />

      {/* Page Body */}
      <div className="space-y-6">{children}</div>

      {/* Connected Workflow Footer Navigation */}
      <div className="flex flex-col-reverse gap-3 border-t border-border/80 pt-6 sm:flex-row sm:items-center sm:justify-between">
        {previousRoute ? (
          <Link
            to={previousRoute.path}
            className={cn(
              buttonVariants({ variant: "outline" }),
              "group justify-center sm:justify-start"
            )}
          >
            <ArrowLeft
              className="size-4 transition-transform duration-150 group-hover:-translate-x-0.5"
              aria-hidden="true"
            />
            <span className="text-muted-foreground">Previous:</span>
            <span>{previousRoute.label}</span>
          </Link>
        ) : (
          <p className="hidden text-xs text-muted-foreground sm:block">
            Step 01 of {WORKFLOW_ROUTES.length} · Campaign planning entry point
          </p>
        )}

        {nextRoute ? (
          <Link
            to={nextRoute.path}
            className={cn(
              buttonVariants({ variant: "default" }),
              "group justify-center sm:justify-end"
            )}
          >
            <span>Continue to {nextRoute.label}</span>
            <ArrowRight
              className="size-4 transition-transform duration-150 group-hover:translate-x-0.5"
              aria-hidden="true"
            />
          </Link>
        ) : (
          <Link
            to="/"
            className={cn(
              buttonVariants({ variant: "outline" }),
              "group justify-center sm:justify-end"
            )}
          >
            <RotateCcw
              className="size-3.5 transition-transform duration-200 group-hover:-rotate-45"
              aria-hidden="true"
            />
            <span>Return to Campaign Brief</span>
          </Link>
        )}
      </div>
    </div>
  );
}
