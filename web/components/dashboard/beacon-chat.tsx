"use client"

import { useState } from "react"
import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Send, Zap } from "lucide-react"
import { ScrollAnimatedCard } from "@/components/scroll-animated-card"

interface Message {
  id: string
  content: string
  sender: "user" | "beacon"
  timestamp: Date
}

interface BeaconChatProps {
  projectData: any
}

export function BeaconChat({ projectData }: BeaconChatProps) {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: "1",
      content: projectData.beaconChat.initialMessage,
      sender: "beacon",
      timestamp: new Date(Date.now() - 60000),
    },
  ])
  const [input, setInput] = useState("")
  const [isLoading, setIsLoading] = useState(false)

  const handleSendMessage = async () => {
    if (!input.trim()) return

    const userMessage: Message = {
      id: Date.now().toString(),
      content: input,
      sender: "user",
      timestamp: new Date(),
    }

    setMessages((prev) => [...prev, userMessage])
    setInput("")
    setIsLoading(true)

    setTimeout(() => {
      const beaconMessage: Message = {
        id: (Date.now() + 1).toString(),
        content:
          "Great question! I noticed that your database queries could be optimized with better indexing. Would you like me to analyze the specific queries?",
        sender: "beacon",
        timestamp: new Date(),
      }
      setMessages((prev) => [...prev, beaconMessage])
      setIsLoading(false)
    }, 1000)
  }

  return (
    <ScrollAnimatedCard>
      <Card className="border border-border/50 bg-card/50 flex flex-col h-[600px]">
        <div className="p-4 border-b border-border/30 bg-card/50">
          <div className="flex items-center gap-2">
            <Zap className="w-5 h-5 text-accent" />
            <h2 className="text-lg font-semibold text-foreground">Beacon Chat</h2>
          </div>
        </div>

        <ScrollArea className="flex-1 p-4">
          <div className="space-y-4">
            {messages.map((message) => (
              <div key={message.id} className={`flex ${message.sender === "user" ? "justify-end" : "justify-start"}`}>
                <div
                  className={`max-w-xs px-4 py-2 rounded-lg text-sm ${
                    message.sender === "user"
                      ? "bg-accent/20 text-accent"
                      : "bg-background/60 text-foreground border border-border/30"
                  }`}
                >
                  {message.content}
                </div>
              </div>
            ))}
            {isLoading && (
              <div className="flex justify-start">
                <div className="bg-background/60 text-foreground px-4 py-2 rounded-lg border border-border/30">
                  <div className="flex gap-1">
                    <div className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce" />
                    <div className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce delay-100" />
                    <div className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce delay-200" />
                  </div>
                </div>
              </div>
            )}
          </div>
        </ScrollArea>

        <div className="p-4 border-t border-border/30 space-y-3">
          <div className="space-y-2">
            <Button
              size="sm"
              variant="ghost"
              className="w-full justify-start text-xs text-muted-foreground hover:text-foreground"
            >
              /open - Open files from your project
            </Button>
            <Button
              size="sm"
              variant="ghost"
              className="w-full justify-start text-xs text-muted-foreground hover:text-foreground"
            >
              /analyze - Analyze code performance
            </Button>
          </div>

          <div className="flex gap-2">
            <Input
              placeholder="Ask Beacon..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleSendMessage()}
              className="text-sm bg-background/60 border-border/50 text-foreground placeholder:text-muted-foreground"
            />
            <Button
              size="sm"
              onClick={handleSendMessage}
              disabled={!input.trim() || isLoading}
              className="bg-accent/20 text-accent hover:bg-accent/30 disabled:opacity-50"
            >
              <Send className="w-4 h-4" />
            </Button>
          </div>
        </div>
      </Card>
    </ScrollAnimatedCard>
  )
}
