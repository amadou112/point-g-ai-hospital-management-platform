"use client";

import { motion, AnimatePresence } from "framer-motion";

/**
 * Renders the value immediately (no from-zero animation, which would race
 * background refetches and confuse assistive tech / tests reading the DOM
 * synchronously) with a subtle fade+rise transition whenever it changes.
 */
export function CountUp({ value, className }: { value: number; className?: string }) {
  return (
    <AnimatePresence mode="popLayout" initial={false}>
      <motion.span
        key={value}
        initial={{ opacity: 0, y: 6 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, y: -6 }}
        transition={{ duration: 0.3, ease: [0.22, 1, 0.36, 1] }}
        className={className}
      >
        {value.toLocaleString()}
      </motion.span>
    </AnimatePresence>
  );
}
