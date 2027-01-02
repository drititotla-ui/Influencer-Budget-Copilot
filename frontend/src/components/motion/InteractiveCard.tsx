import type { MouseEvent as ReactMouseEvent, ReactNode } from "react";
import {
  motion,
  useMotionTemplate,
  useMotionValue,
  useReducedMotion,
  useSpring,
} from "motion/react";
import { SPRING_SNAPPY } from "@/lib/motion";
import { cn } from "@/lib/utils";

export interface InteractiveCardProps {
  children: ReactNode;
  className?: string;
  enableTilt?: boolean;
  delay?: number;
}

/**
 * Dimensional surface card with subtle pointer-responsive tilt, radial lavender
 * spotlight sheen, spring hover lift, and accessible reduced-motion fallback.
 */
export function InteractiveCard({
  children,
  className,
  enableTilt = true,
  delay = 0,
}: InteractiveCardProps) {
  const prefersReducedMotion = useReducedMotion();
  const pointerX = useMotionValue(50);
  const pointerY = useMotionValue(50);
  const tiltX = useMotionValue(0);
  const tiltY = useMotionValue(0);
  const sheenOpacity = useMotionValue(0);

  const springRotateX = useSpring(tiltX, { stiffness: 260, damping: 24 });
  const springRotateY = useSpring(tiltY, { stiffness: 260, damping: 24 });
  const springSheenOpacity = useSpring(sheenOpacity, { stiffness: 260, damping: 28 });

  const sheenBackground = useMotionTemplate`radial-gradient(280px circle at ${pointerX}% ${pointerY}%, rgb(240 236 250 / 0.8), transparent 68%)`;

  const handleMouseMove = (event: ReactMouseEvent<HTMLDivElement>) => {
    if (prefersReducedMotion) {
      return;
    }
    const rect = event.currentTarget.getBoundingClientRect();
    const xPct = ((event.clientX - rect.left) / rect.width) * 100;
    const yPct = ((event.clientY - rect.top) / rect.height) * 100;
    pointerX.set(xPct);
    pointerY.set(yPct);

    if (enableTilt) {
      const normalizedX = (xPct - 50) / 50;
      const normalizedY = (yPct - 50) / 50;
      tiltX.set(-normalizedY * 3.2);
      tiltY.set(normalizedX * 3.2);
    }
  };

  const handleMouseEnter = () => {
    if (!prefersReducedMotion) {
      sheenOpacity.set(1);
    }
  };

  const handleMouseLeave = () => {
    sheenOpacity.set(0);
    tiltX.set(0);
    tiltY.set(0);
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={prefersReducedMotion ? undefined : { y: -3 }}
      whileTap={prefersReducedMotion ? undefined : { scale: 0.992 }}
      transition={{
        opacity: { duration: 0.28, delay },
        y: SPRING_SNAPPY,
        scale: SPRING_SNAPPY,
      }}
      onMouseMove={handleMouseMove}
      onMouseEnter={handleMouseEnter}
      onMouseLeave={handleMouseLeave}
      style={
        prefersReducedMotion || !enableTilt
          ? undefined
          : {
              rotateX: springRotateX,
              rotateY: springRotateY,
              transformPerspective: 900,
              transformStyle: "preserve-3d",
            }
      }
      className={cn(
        "relative overflow-hidden rounded-xl border border-border/90 bg-card text-card-foreground shadow-(--shadow-card) transition-[border-color,box-shadow] duration-200 hover:border-lavender-border hover:shadow-(--shadow-card-hover)",
        className
      )}
    >
      {/* Pointer-responsive ambient lavender spotlight */}
      {!prefersReducedMotion && (
        <motion.div
          aria-hidden="true"
          style={{
            background: sheenBackground,
            opacity: springSheenOpacity,
          }}
          className="pointer-events-none absolute inset-0 z-0"
        />
      )}
      <div className="relative z-10 h-full">{children}</div>
    </motion.div>
  );
}
