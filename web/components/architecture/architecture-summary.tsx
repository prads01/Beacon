import { Card } from "@/components/ui/card"

export function ArchitectureSummary() {
  return (
    <Card className="border border-border/50 bg-card/50 p-6 mb-6">
      <h2 className="text-sm font-semibold text-foreground mb-3">Architecture Overview</h2>
      <p className="text-sm text-muted-foreground leading-relaxed">
        Beacon Architecture visualizes how AI-driven refactoring, benchmarking, and collaboration modules interact
        across client, API, processing, data, and AI layers. Each connection represents a real-time data flow and system
        relationship.
      </p>
    </Card>
  )
}
