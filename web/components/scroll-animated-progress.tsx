"use client"

import { useScrollAnimation } from "@/hooks/use-scroll-animation"
import { useProgressAnimation } from "@/hooks/use-progress-animation"

interface ScrollAnimatedProgressProps {
  value: number
  max?: number
  showLabel?: boolean
  className?: string
}

export function ScrollAnimatedProgress({
  value,
  max = 100,
  showLabel = true,
  className = "",
}: ScrollAnimatedProgressProps) {
  const { ref, isVisible } = useScrollAnimation()
  const animatedValue = useProgressAnimation({
    targetValue: value,
    duration: 1200,
    isVisible,
  })

  const percentage = (animatedValue / max) * 100

  return (
    <div ref={ref} className={className}>
      <div className="relative h-2 bg-muted rounded-full overflow-hidden">
        <div
          className="absolute h-full bg-accent rounded-full transition-all duration-100 ease-out"
          style={{
            width: `${percentage}%`,
          }}
        />
      </div>
      {showLabel && (
        <div className="text-sm text-muted-foreground mt-1">
          {Math.round(animatedValue)}/{max}
        </div>
      )}
    </div>
  )
}
