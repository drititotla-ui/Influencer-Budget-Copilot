import type { Transition } from "motion/react";

export const MOTION_EASE: [number, number, number, number] = [0.22, 1, 0.36, 1];

export const PAGE_TRANSITION: Transition = {
  duration: 0.28,
  ease: MOTION_EASE,
};

export const SPRING_SNAPPY: Transition = {
  type: "spring",
  stiffness: 460,
  damping: 32,
  mass: 0.8,
};

export const SPRING_GENTLE: Transition = {
  type: "spring",
  stiffness: 320,
  damping: 30,
};

export const NAV_INDICATOR_SPRING: Transition = {
  type: "spring",
  stiffness: 440,
  damping: 34,
};

export const DRAWER_SPRING: Transition = {
  type: "spring",
  stiffness: 380,
  damping: 35,
};

export const CARD_STAGGER_DELAY = 0.055;
