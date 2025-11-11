"use client"

import { useEffect, useState } from "react"

interface UseProgressAnimationOptions {
  targetValue: number
  duration?: number
  isVisible: boolean
}

export function useProgressAnimation({ targetValue, duration = 1200, isVisible }: UseProgressAnimationOptions) {
  const [animatedValue, setAnimatedValue] = useState(0)

  useEffect(() => {
    if (!isVisible) return

    let startTime: number
    let animationFrame: number

    const animate = (timestamp: number) => {
      if (!startTime) startTime = timestamp
      const progress = (timestamp - startTime) / duration
      const currentValue = Math.min(progress * targetValue, targetValue)

      setAnimatedValue(currentValue)

      if (progress < 1) {
        animationFrame = requestAnimationFrame(animate)
      }
    }

    animationFrame = requestAnimationFrame(animate)

    return () => cancelAnimationFrame(animationFrame)
  }, [targetValue, duration, isVisible])

  return animatedValue
}
