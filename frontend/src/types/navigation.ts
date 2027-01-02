import type { LucideIcon } from "lucide-react";

export interface WorkflowRouteItem {
  readonly path: string;
  readonly step: number;
  readonly stepCode: string;
  readonly eyebrow: string;
  readonly label: string;
  readonly shortDescription: string;
  readonly icon: LucideIcon;
  readonly plannedIssue: string;
}
