"use client"

import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { useEffect, useState, useRef } from "react"
import mermaid from "mermaid"
import { ChevronDown } from "lucide-react"

interface ArchitectureVisualizationProps {
  selectedComponent: string | null
  onSelectComponent: (component: string | null) => void
  architectureData?: any
}

export function ArchitectureVisualization({
  selectedComponent,
  onSelectComponent,
  architectureData,
}: ArchitectureVisualizationProps) {
  const mermaidRef = useRef<HTMLDivElement>(null)
  const [visibleLayers, setVisibleLayers] = useState({
    client: true,
    api: true,
    processing: true,
    data: true,
    ai: true,
  })
  const [showLayerToggle, setShowLayerToggle] = useState(false)

  const layers = architectureData?.layers || [
    { key: "client", label: "Client Layer", color: "#f0f0f0", border: "#999" },
    { key: "api", label: "API Layer", color: "#e8f4f8", border: "#0066cc" },
    { key: "processing", label: "Processing", color: "#fff3e0", border: "#ff9800" },
    { key: "data", label: "Data Layer", color: "#f3e5f5", border: "#9c27b0" },
    { key: "ai", label: "AI Service", color: "#e8f5e9", border: "#4caf50" },
  ]

  const mermaidDiagram =
    architectureData?.diagram ||
    `graph TB
    subgraph Client["🖥️ Client Layer"]
        UI["React UI Components<br/>Dashboard, Benchmark, Skills"]
        State["State Management<br/>Beacon Chat, Todos"]
    end

    subgraph API["🔗 API Layer"]
        Auth["Authentication<br/>GitHub OAuth"]
        Endpoints["REST Endpoints<br/>Projects, Refactors, Analytics"]
    end

    subgraph Processing["⚙️ Processing Layer"]
        Analyzer["Code Analyzer<br/>Real-time Monitoring"]
        Benchmarker["Benchmarker<br/>Performance Metrics"]
        Refactor["Refactor Engine<br/>AI-Powered Suggestions"]
    end

    subgraph Data["💾 Data Layer"]
        Cache["Cache<br/>Redis"]
        DB["Database<br/>PostgreSQL"]
        FileStore["File Storage<br/>Project Code"]
    end

    subgraph AI["🤖 AI Service"]
        LLM["Language Model<br/>Code Analysis"]
        Embeddings["Embeddings<br/>Similarity Search"]
    end

    UI -->|fetch| Endpoints
    State -->|query| Endpoints
    Endpoints -->|process| Analyzer
    Endpoints -->|authenticate| Auth
    Analyzer -->|benchmark| Benchmarker
    Analyzer -->|suggest| Refactor
    Benchmarker -->|store| DB
    Refactor -->|analyze| LLM
    LLM -->|query| Embeddings
    Analyzer -->|cache| Cache
    FileStore -->|read| Analyzer

    classDef client fill:#f0f0f0,stroke:#999,color:#333
    classDef api fill:#e8f4f8,stroke:#0066cc,color:#333
    classDef processing fill:#fff3e0,stroke:#ff9800,color:#333
    classDef data fill:#f3e5f5,stroke:#9c27b0,color:#333
    classDef ai fill:#e8f5e9,stroke:#4caf50,color:#333`

  useEffect(() => {
    if (mermaidRef.current) {
      mermaid.contentLoaded()
    }
  }, [])

  useEffect(() => {
    // Apply opacity to hidden layers
    if (mermaidRef.current) {
      const mermaidSvg = mermaidRef.current.querySelector("svg")
      if (mermaidSvg) {
        layers.forEach((layer) => {
          if (!visibleLayers[layer.key as keyof typeof visibleLayers]) {
            const elements = mermaidSvg.querySelectorAll(`[id*="${layer.key}"]`)
            elements.forEach((el) => {
              ;(el as HTMLElement).style.opacity = "0.3"
              ;(el as HTMLElement).style.pointerEvents = "none"
            })
          } else {
            const elements = mermaidSvg.querySelectorAll(`[id*="${layer.key}"]`)
            elements.forEach((el) => {
              ;(el as HTMLElement).style.opacity = "1"
              ;(el as HTMLElement).style.pointerEvents = "auto"
            })
          }
        })
      }
    }
  }, [visibleLayers])

  const toggleLayer = (layerKey: string) => {
    setVisibleLayers((prev) => ({
      ...prev,
      [layerKey]: !prev[layerKey as keyof typeof prev],
    }))
  }

  return (
    <Card className="border border-border/50 bg-card/50 p-6">
      <div className="mb-6 flex items-center justify-between">
        <h2 className="text-xl font-semibold text-foreground">System Architecture</h2>
        <Badge variant="outline" className="text-xs">
          Interactive Diagram
        </Badge>
      </div>

      <div className="bg-background/60 rounded-lg p-4 border border-border/30 overflow-visible">
        <div
          ref={mermaidRef}
          className="mermaid flex justify-center"
          style={{ display: "flex", justifyContent: "center", minHeight: "600px" }}
        >
          {mermaidDiagram}
        </div>
      </div>

      <div className="mt-6 pt-6 border-t border-border/30">
        <button
          onClick={() => setShowLayerToggle(!showLayerToggle)}
          className="flex items-center gap-2 text-sm font-semibold text-foreground hover:text-accent transition-colors mb-3"
        >
          <span>Layer Guide</span>
          <ChevronDown className={`w-4 h-4 transition-transform ${showLayerToggle ? "rotate-180" : ""}`} />
        </button>

        {showLayerToggle && (
          <div className="grid grid-cols-2 gap-3 text-xs">
            {layers.map((layer) => (
              <button
                key={layer.key}
                onClick={() => toggleLayer(layer.key)}
                className={`flex items-center gap-2 p-2 rounded transition-opacity ${
                  visibleLayers[layer.key as keyof typeof visibleLayers] ? "opacity-100" : "opacity-50"
                }`}
              >
                <input
                  type="checkbox"
                  checked={visibleLayers[layer.key as keyof typeof visibleLayers]}
                  onChange={() => {}}
                  className="w-3 h-3 rounded cursor-pointer"
                />
                <div
                  className="w-3 h-3 rounded border"
                  style={{
                    backgroundColor: layer.color,
                    borderColor: layer.border,
                  }}
                />
                <span className="text-muted-foreground">{layer.label}</span>
              </button>
            ))}
          </div>
        )}
      </div>
    </Card>
  )
}
