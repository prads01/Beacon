"use client"

import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { ChevronDown, Code, TrendingUp, Copy } from "lucide-react"
import { useState } from "react"

interface RefactorCardProps {
  id: string
  filename: string
  module: string
  beforeTime: number
  afterTime: number
  improvement: number
  timestamp: string
  codeSnippet: {
    before: string
    after: string
  }
  summary: string
}

export function RefactorCard({
  id,
  filename,
  module,
  beforeTime,
  afterTime,
  improvement,
  timestamp,
  codeSnippet,
  summary,
}: RefactorCardProps) {
  const [isExpanded, setIsExpanded] = useState(false)

  const handleCopy = () => {
    const report = `File: ${filename}\nModule: ${module}\nBefore: ${beforeTime}ms\nAfter: ${afterTime}ms\nImprovement: ${improvement.toFixed(1)}%\n\n${summary}`
    navigator.clipboard.writeText(report)
  }

  return (
    <div className="max-w-3xl mx-auto">
      <Card className="border border-border/50 bg-card overflow-hidden">
        <button
          onClick={() => setIsExpanded(!isExpanded)}
          className="w-full p-5 hover:bg-background/40 transition-colors text-left"
        >
          <div className="flex items-center gap-4 justify-between">
            <div className="flex items-center gap-3 min-w-0 flex-1">
              <Code className="w-4 h-4 text-muted-foreground flex-shrink-0" />
              <span className="font-semibold text-foreground truncate">{filename}</span>
            </div>

            <Badge variant="outline" className="text-xs flex-shrink-0">
              {module}
            </Badge>

            <div className="text-sm text-muted-foreground flex-shrink-0 hidden sm:block">{beforeTime}ms</div>

            <div className="text-sm text-accent font-semibold flex-shrink-0 hidden md:block">{afterTime}ms</div>

            <div className="flex items-center gap-1 font-semibold text-accent flex-shrink-0 hidden lg:flex">
              <TrendingUp className="w-4 h-4" />
              <span>+{improvement.toFixed(1)}%</span>
            </div>

            <span className="text-xs text-muted-foreground flex-shrink-0 hidden sm:inline">{timestamp}</span>

            <ChevronDown
              className={`w-5 h-5 text-muted-foreground flex-shrink-0 transition-transform ${
                isExpanded ? "rotate-180" : ""
              }`}
            />
          </div>
        </button>

        {isExpanded && (
          <div className="border-t border-border/30 bg-background/40 p-6 space-y-6 animate-in slide-in-from-top-2 duration-200">
            {/* Code Comparison */}
            <div>
              <h4 className="font-semibold text-foreground mb-4">Code Comparison</h4>
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                <div>
                  <div className="flex items-center gap-2 mb-2">
                    <div className="w-2 h-2 rounded-full bg-red-500/60" />
                    <span className="text-xs font-semibold text-foreground">Before Refactor</span>
                  </div>
                  <pre className="bg-foreground/5 border border-border/50 rounded p-3 text-xs text-foreground overflow-x-auto font-mono leading-relaxed">
                    <code>{codeSnippet.before}</code>
                  </pre>
                </div>

                <div>
                  <div className="flex items-center gap-2 mb-2">
                    <div className="w-2 h-2 rounded-full bg-accent/60" />
                    <span className="text-xs font-semibold text-foreground">After Refactor</span>
                  </div>
                  <pre className="bg-foreground/5 border border-border/50 rounded p-3 text-xs text-foreground overflow-x-auto font-mono leading-relaxed">
                    <code>{codeSnippet.after}</code>
                  </pre>
                </div>
              </div>
            </div>

            {/* Performance Metrics */}
            <div className="bg-accent/5 border border-accent/20 rounded-lg p-4">
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
                <div>
                  <p className="text-xs text-muted-foreground mb-1">Before Runtime</p>
                  <p className="text-lg font-bold text-foreground">{beforeTime}ms</p>
                </div>
                <div>
                  <p className="text-xs text-muted-foreground mb-1">After Runtime</p>
                  <p className="text-lg font-bold text-accent">{afterTime}ms</p>
                </div>
                <div>
                  <p className="text-xs text-muted-foreground mb-1">Improvement</p>
                  <p className="text-lg font-bold text-accent">+{improvement.toFixed(1)}%</p>
                </div>
              </div>
            </div>

            {/* Summary */}
            <div className="space-y-2">
              <p className="text-sm font-semibold text-foreground">Optimization Summary</p>
              <p className="text-sm text-muted-foreground leading-relaxed">{summary}</p>
            </div>

            {/* Actions */}
            <div className="flex gap-3 pt-2">
              <Button size="sm" onClick={handleCopy} className="bg-accent/10 text-accent hover:bg-accent/20 border-0">
                <Copy className="w-4 h-4 mr-2" />
                Copy Report
              </Button>
            </div>
          </div>
        )}
      </Card>
    </div>
  )
}
