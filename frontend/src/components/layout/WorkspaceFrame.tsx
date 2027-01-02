import type { ReactNode } from "react";
import type { LucideIcon } from "lucide-react";
import { Card } from "@/components/ui/card";

export interface WorkspaceFrameProps {
  icon: LucideIcon;
  label: string;
  endpointTag?: string;
  title: string;
  description: string;
  children?: ReactNode;
}

/**
 * Dimensional workspace shell reserving the primary interactive canvas
 * for each route's upcoming form, table, chart, timeline, or evaluator.
 */
export function WorkspaceFrame({
  icon: Icon,
  label,
  endpointTag,
  title,
  description,
  children,
}: WorkspaceFrameProps) {
  return (
    <Card className="overflow-hidden border-border/90 bg-card shadow-(--shadow-elevated)">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-lavender-border/60 bg-lavender/70 px-5 py-3">
        <div className="flex items-center gap-2 text-xs font-semibold tracking-[-0.01em] text-foreground/85">
          <span className="flex size-5 items-center justify-center rounded-md border border-lavender-border/70 bg-card text-primary shadow-2xs">
            <Icon className="size-3" aria-hidden="true" />
          </span>
          <span>{label}</span>
        </div>

        <div className="flex items-center gap-2">
          {endpointTag && (
            <code className="hidden rounded-md border border-border bg-card px-2 py-0.5 font-mono text-[10.5px] font-medium text-muted-foreground sm:inline-block">
              {endpointTag}
            </code>
          )}
          <span className="inline-flex items-center gap-1.5 rounded-full border border-info-border bg-info px-2.5 py-0.5 text-[10.5px] font-medium text-info-foreground">
            <span className="size-1.5 rounded-full bg-info-accent" aria-hidden="true" />
            Shell ready
          </span>
        </div>
      </div>

      <div className="relative p-5 sm:p-6">
        <div className="surface-dot-grid relative overflow-hidden rounded-xl border border-dashed border-lavender-border bg-card/85 px-5 py-6 sm:px-6 sm:py-7">
          <div className="relative z-10 flex flex-col items-start justify-between gap-4 sm:flex-row sm:items-center">
            <div className="max-w-xl space-y-1.5">
              <p className="text-[15px] font-semibold tracking-[-0.015em] text-foreground">
                {title}
              </p>
              <p className="text-[13px] leading-relaxed text-muted-foreground">
                {description}
              </p>
            </div>
            <span
              aria-hidden="true"
              className="flex size-12 shrink-0 items-center justify-center rounded-2xl border border-lavender-border bg-card text-primary shadow-[0_6px_16px_-6px_rgb(44_34_128/0.18)]"
            >
              <Icon className="size-5" />
            </span>
          </div>
        </div>

        {children && <div className="mt-5">{children}</div>}
      </div>
    </Card>
  );
}
