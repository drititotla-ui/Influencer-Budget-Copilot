import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const badgeVariants = cva(
  "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[11px] font-medium leading-4 whitespace-nowrap transition-colors",
  {
    variants: {
      variant: {
        default: "border-transparent bg-primary text-primary-foreground",
        lavender:
          "border-lavender-border bg-lavender/90 text-accent-foreground",
        info:
          "border-info-border bg-info text-info-foreground",
        glass:
          "border-white/22 bg-white/12 text-white backdrop-blur-sm",
        secondary: "border-transparent bg-secondary text-secondary-foreground",
        outline: "border-border bg-card/85 text-foreground/85",
        warning:
          "border-warning-border bg-warning text-warning-foreground shadow-[0_1px_2px_0_rgb(120_80_20/0.06)]",
        muted: "border-border-subtle bg-muted/90 text-muted-foreground",
      },
    },
    defaultVariants: {
      variant: "default",
    },
  }
);

export interface BadgeProps
  extends React.HTMLAttributes<HTMLSpanElement>,
    VariantProps<typeof badgeVariants> {}

function Badge({ className, variant, ...props }: BadgeProps) {
  return (
    <span className={cn(badgeVariants({ variant }), className)} {...props} />
  );
}

export { Badge, badgeVariants };
