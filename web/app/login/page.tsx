"use client"

import { useRouter } from "next/navigation"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { Github, Zap } from "lucide-react"

export default function LoginPage() {
  const router = useRouter()

  const handleGitHubLogin = () => {
    router.push("/dashboard")
  }

  const handleDemoLogin = () => {
    router.push("/dashboard")
  }

  return (
    <div className="min-h-screen bg-background flex flex-col items-center justify-center px-4 relative overflow-hidden">
      <div className="absolute top-20 right-20 w-72 h-72 bg-accent/5 rounded-full blur-3xl pointer-events-none beacon-glow" />
      <div className="absolute bottom-20 left-20 w-96 h-96 bg-accent/3 rounded-full blur-3xl pointer-events-none opacity-50" />

      <div className="relative z-10 w-full max-w-md">
        {/* Header */}
        <div className="text-center mb-12">
          <div className="flex items-center justify-center mb-6">
            <div className="relative">
              <Zap className="w-10 h-10 text-accent beacon-glow" strokeWidth={1.5} />
              <div className="absolute inset-0 bg-accent/20 rounded-full blur-lg" />
            </div>
          </div>
          <h1 className="text-4xl font-bold text-foreground mb-3 text-balance">Beacon</h1>
          <p className="text-muted-foreground text-lg">Your AI buddy for code excellence</p>
        </div>

        <Card className="border border-border bg-card shadow-md">
          <div className="p-8">
            <div className="space-y-6">
              <div className="space-y-2 text-center">
                <h2 className="text-2xl font-semibold text-foreground">Welcome</h2>
                <p className="text-sm text-muted-foreground">Sign in with your GitHub account to get started</p>
              </div>

              <Button
                onClick={handleGitHubLogin}
                className="w-full h-12 bg-primary hover:bg-primary/90 text-primary-foreground font-semibold rounded-lg transition-all duration-200 hover:shadow-md"
              >
                <Github className="w-5 h-5 mr-2" />
                Sign in with GitHub
              </Button>

              <div className="relative">
                <div className="absolute inset-0 flex items-center">
                  <div className="w-full border-t border-border" />
                </div>
                <div className="relative flex justify-center text-sm">
                  <span className="px-2 bg-card text-muted-foreground">or continue as demo</span>
                </div>
              </div>

              <Button
                onClick={handleDemoLogin}
                variant="outline"
                className="w-full h-12 border-border text-foreground hover:bg-secondary font-semibold rounded-lg transition-all duration-200 bg-transparent"
              >
                Try Demo
              </Button>
            </div>

            <div className="mt-8 pt-6 border-t border-border space-y-4">
              <div className="flex items-start gap-3">
                <div className="w-5 h-5 rounded-full bg-accent/20 flex items-center justify-center flex-shrink-0 mt-0.5">
                  <div className="w-1.5 h-1.5 rounded-full bg-accent" />
                </div>
                <p className="text-sm text-muted-foreground">Real-time code analysis powered by AI</p>
              </div>
              <div className="flex items-start gap-3">
                <div className="w-5 h-5 rounded-full bg-accent/20 flex items-center justify-center flex-shrink-0 mt-0.5">
                  <div className="w-1.5 h-1.5 rounded-full bg-accent" />
                </div>
                <p className="text-sm text-muted-foreground">Performance benchmarking and insights</p>
              </div>
              <div className="flex items-start gap-3">
                <div className="w-5 h-5 rounded-full bg-accent/20 flex items-center justify-center flex-shrink-0 mt-0.5">
                  <div className="w-1.5 h-1.5 rounded-full bg-accent" />
                </div>
                <p className="text-sm text-muted-foreground">Personalized skill mapping and progress</p>
              </div>
            </div>
          </div>
        </Card>

        {/* Footer */}
        <div className="mt-8 text-center">
          <p className="text-xs text-muted-foreground">
            By signing in, you agree to our Terms of Service and Privacy Policy
          </p>
        </div>
      </div>
    </div>
  )
}
