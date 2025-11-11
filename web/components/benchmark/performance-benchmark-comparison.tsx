"use client"

import { Card } from "@/components/ui/card"
import { TrendingUp, Zap } from "lucide-react"
import { ScrollAnimatedCard } from "@/components/scroll-animated-card"

interface PerformanceBenchmarkComparisonProps {
  benchmarkData: any
}

export function PerformanceBenchmarkComparison({ benchmarkData }: PerformanceBenchmarkComparisonProps) {
  const totalBeforeTime = benchmarkData.performanceComparison.totalBeforeTime
  const totalAfterTime = benchmarkData.performanceComparison.totalAfterTime
  const improvementPercent = benchmarkData.performanceComparison.improvementPercent
  const filesRefactored = benchmarkData.performanceComparison.filesRefactored
  const timeComplexityData = benchmarkData.timeComplexityBreakdown

  const comparisonData = [
    {
      name: "Total Runtime",
      before: totalBeforeTime,
      after: totalAfterTime,
    },
  ]

  return (
    <div className="space-y-8 mb-12">
      {/* Main Comparison Section */}
      <div>
        {/* Side-by-Side Comparison Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
          {/* Before Card */}
          <ScrollAnimatedCard>
            <Card className="border border-border/50 bg-card p-6">
              <div className="flex items-center gap-2 mb-4">
                <div className="w-3 h-3 rounded-full bg-red-500/60"></div>
                <h3 className="text-sm font-semibold text-foreground">Before Refactor</h3>
              </div>
              <div className="mb-4">
                <p className="text-xs text-muted-foreground mb-1">Total Runtime</p>
                <p className="text-3xl font-bold text-foreground">{totalBeforeTime}ms</p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground mb-1">Avg Time Complexity</p>
                <p className="text-lg font-semibold text-foreground">O(n²) - O(n)</p>
              </div>
            </Card>
          </ScrollAnimatedCard>

          {/* Arrow / Improvement Card */}
          <ScrollAnimatedCard delay={100}>
            <div className="flex items-center justify-center">
              <Card className="border-2 border-accent/40 bg-accent/5 p-6 w-full">
                <div className="flex flex-col items-center justify-center h-full gap-2">
                  <TrendingUp className="w-6 h-6 text-accent" />
                  <div className="text-center">
                    <p className="text-xs text-muted-foreground mb-1">Improvement</p>
                    <p className="text-3xl font-bold text-accent">{improvementPercent}%</p>
                    <p className="text-xs text-muted-foreground mt-2">Saved {totalBeforeTime - totalAfterTime}ms</p>
                  </div>
                </div>
              </Card>
            </div>
          </ScrollAnimatedCard>

          {/* After Card */}
          <ScrollAnimatedCard delay={200}>
            <Card className="border border-border/50 bg-card p-6">
              <div className="flex items-center gap-2 mb-4">
                <div className="w-3 h-3 rounded-full bg-green-500/60"></div>
                <h3 className="text-sm font-semibold text-foreground">After Refactor</h3>
              </div>
              <div className="mb-4">
                <p className="text-xs text-muted-foreground mb-1">Total Runtime</p>
                <p className="text-3xl font-bold text-foreground">{totalAfterTime}ms</p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground mb-1">Avg Time Complexity</p>
                <p className="text-lg font-semibold text-accent">O(1)</p>
              </div>
            </Card>
          </ScrollAnimatedCard>
        </div>

        {/* Summary Insight Card */}
        <ScrollAnimatedCard>
          <Card className="border border-accent/20 bg-accent/5 p-6">
            <div className="flex items-start gap-3">
              <Zap className="w-5 h-5 text-accent flex-shrink-0 mt-0.5" />
              <div>
                <p className="font-semibold text-foreground mb-1">Optimization Insights</p>
                <p className="text-sm text-muted-foreground">
                  Beacon optimized total runtime from {totalBeforeTime}ms to {totalAfterTime}ms across {filesRefactored}{" "}
                  files, improving overall efficiency by{" "}
                  <span className="font-semibold text-accent">{improvementPercent}%</span>. Key improvements included
                  eliminating N+1 queries, replacing linear searches with O(1) operations, and parallelizing sequential
                  database queries.
                </p>
              </div>
            </div>
          </Card>
        </ScrollAnimatedCard>
      </div>

      {/* Time Complexity Breakdown */}
      <ScrollAnimatedCard>
        <div className="bg-background/40 rounded-lg p-6 border border-border/30">
          <h3 className="text-lg font-semibold text-foreground mb-4">Time Complexity Improvements</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border/30">
                  <th className="text-left py-3 px-4 text-muted-foreground font-medium">Category</th>
                  <th className="text-left py-3 px-4 text-muted-foreground font-medium">Before</th>
                  <th className="text-left py-3 px-4 text-muted-foreground font-medium">After</th>
                  <th className="text-left py-3 px-4 text-muted-foreground font-medium">Files</th>
                </tr>
              </thead>
              <tbody>
                {timeComplexityData.map((row: any, idx: number) => (
                  <tr key={idx} className="border-b border-border/20 hover:bg-background/50 transition-colors">
                    <td className="py-3 px-4 text-foreground font-medium">{row.category}</td>
                    <td className="py-3 px-4 text-muted-foreground">{row.before}</td>
                    <td className="py-3 px-4">
                      <span className="text-accent font-semibold">{row.after}</span>
                    </td>
                    <td className="py-3 px-4 text-muted-foreground">{row.files}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </ScrollAnimatedCard>
    </div>
  )
}
