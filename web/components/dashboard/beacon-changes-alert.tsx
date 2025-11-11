"use client"

import { useState } from "react"
import { X } from "lucide-react"
import { Button } from "@/components/ui/button"
import { useToast } from "@/hooks/use-toast"

export function BeaconChangesAlert() {
  const [isVisible, setIsVisible] = useState(true)
  const [isLoading, setIsLoading] = useState(false)
  const { toast } = useToast()

  const handlePushChanges = async () => {
    setIsLoading(true)

    // Simulate push operation with 2-3 second delay
    await new Promise((resolve) => setTimeout(resolve, 2500))

    // Show success toast
    toast({
      title: "Changes successfully pushed",
      description: "Commit: 'Refactor optimization by Beacon.'",
    })

    // Fade out the alert
    setIsLoading(false)
    setIsVisible(false)
  }

  const handleDismiss = () => {
    setIsVisible(false)
  }

  if (!isVisible) return null

  return (
    <div className="animate-in fade-in slide-in-from-top-2 duration-300">
      <div className="bg-card border-2 border-accent/30 rounded-lg p-6 mb-6 relative overflow-hidden">
        {/* Subtle glow effect */}
        <div className="absolute inset-0 bg-gradient-to-r from-accent/5 via-transparent to-transparent pointer-events-none" />

        <div className="relative z-10 flex items-start justify-between gap-4">
          <div className="flex-1">
            <div className="flex items-center gap-2 mb-2">
              <div className="w-2 h-2 rounded-full bg-accent" />
              <h3 className="text-base font-semibold text-foreground">Beacon detected uncommitted changes</h3>
            </div>
            <p className="text-sm text-muted-foreground">
              Your last session included local refactors that haven't been pushed to the repository. Would you like
              Beacon to push these changes with an AI-generated commit message?
            </p>
          </div>

          {/* Dismiss button */}
          <button
            onClick={handleDismiss}
            className="flex-shrink-0 text-muted-foreground hover:text-foreground transition-colors"
            aria-label="Dismiss"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Action buttons */}
        <div className="flex gap-3 mt-4 relative z-10">
          <Button
            onClick={handlePushChanges}
            disabled={isLoading}
            className="bg-accent hover:bg-accent/90 text-accent-foreground"
            size="sm"
          >
            {isLoading ? "Pushing changes…" : "Push Changes"}
          </Button>
        </div>
      </div>
    </div>
  )
}
