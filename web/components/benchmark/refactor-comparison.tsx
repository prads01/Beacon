"use client"
import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { ChevronDown, Code, Clock, TrendingUp } from "lucide-react"

interface Refactor {
  id: string
  filename: string
  originalTime: number
  optimizedTime: number
  improvement: number
  date: string
  category: string
  codeSnippet: {
    before: string
    after: string
  }
}

interface RefactorComparisonProps {
  selectedFile: string | null
  onSelectFile: (id: string | null) => void
}

const mockRefactors: Refactor[] = [
  {
    id: "1",
    filename: "user-service.ts",
    originalTime: 245,
    optimizedTime: 145,
    improvement: 40.8,
    date: "2 hours ago",
    category: "Database",
    codeSnippet: {
      before: `async function getUsers() {
  const users = [];
  const ids = await db.query('SELECT id FROM users');
  for (const id of ids) {
    const user = await db.query('SELECT * FROM users WHERE id = ?', [id.id]);
    users.push(user);
  }
  return users;
}`,
      after: `async function getUsers() {
  return await db.query('SELECT * FROM users');
}`,
    },
  },
  {
    id: "2",
    filename: "cache-handler.ts",
    originalTime: 185,
    optimizedTime: 92,
    improvement: 50.3,
    date: "4 hours ago",
    category: "Caching",
    codeSnippet: {
      before: `function getCachedValue(key) {
  for (let i = 0; i < cache.length; i++) {
    if (cache[i].key === key) {
      return cache[i].value;
    }
  }
  return null;
}`,
      after: `function getCachedValue(key) {
  return cache.get(key) || null;
}`,
    },
  },
  {
    id: "3",
    filename: "api-routes.ts",
    originalTime: 156,
    optimizedTime: 98,
    improvement: 37.2,
    date: "6 hours ago",
    category: "API Routes",
    codeSnippet: {
      before: `app.get('/users/:id', async (req, res) => {
  const user = await User.findById(req.params.id);
  const posts = await Post.find({ userId: user.id });
  const comments = await Comment.find({ userId: user.id });
  res.json({ user, posts, comments });
});`,
      after: `app.get('/users/:id', async (req, res) => {
  const [user, posts, comments] = await Promise.all([
    User.findById(req.params.id),
    Post.find({ userId: req.params.id }),
    Comment.find({ userId: req.params.id }),
  ]);
  res.json({ user, posts, comments });
});`,
    },
  },
  {
    id: "4",
    filename: "payment-processor.ts",
    originalTime: 312,
    optimizedTime: 156,
    improvement: 50.0,
    date: "8 hours ago",
    category: "Database",
    codeSnippet: {
      before: `async function processPayment(userId, amount) {
  const user = await db.query('SELECT * FROM users WHERE id = ?', [userId]);
  const balance = user.balance;
  await db.query('UPDATE users SET balance = ? WHERE id = ?', [balance - amount, userId]);
}`,
      after: `async function processPayment(userId, amount) {
  await db.query('UPDATE users SET balance = balance - ? WHERE id = ?', [amount, userId]);
}`,
    },
  },
]

export function RefactorComparison({ selectedFile, onSelectFile }: RefactorComparisonProps) {
  const handleToggle = (id: string) => {
    onSelectFile(selectedFile === id ? null : id)
  }

  return (
    <div className="space-y-3">
      {mockRefactors.map((refactor) => {
        const isExpanded = selectedFile === refactor.id
        const improvementPercent = (
          ((refactor.originalTime - refactor.optimizedTime) / refactor.originalTime) *
          100
        ).toFixed(1)

        return (
          <Card key={refactor.id} className="border border-border/50 bg-card/50 overflow-hidden">
            {/* Collapsed View */}
            <button
              onClick={() => handleToggle(refactor.id)}
              className="w-full p-6 hover:bg-background/40 transition-colors text-left"
            >
              <div className="flex items-start justify-between gap-4">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-3">
                    <Code className="w-5 h-5 text-muted-foreground" />
                    <h3 className="text-lg font-semibold text-foreground">{refactor.filename}</h3>
                    <Badge variant="outline" className="text-xs">
                      {refactor.category}
                    </Badge>
                  </div>

                  <div className="grid grid-cols-3 gap-4 text-sm">
                    <div>
                      <p className="text-muted-foreground mb-1">Before Refactor</p>
                      <div className="flex items-baseline gap-1">
                        <span className="text-xl font-bold text-foreground">{refactor.originalTime}ms</span>
                      </div>
                    </div>

                    <div>
                      <p className="text-muted-foreground mb-1">After Refactor</p>
                      <div className="flex items-baseline gap-1">
                        <span className="text-xl font-bold text-accent">{refactor.optimizedTime}ms</span>
                      </div>
                    </div>

                    <div>
                      <p className="text-muted-foreground mb-1">Improvement</p>
                      <div className="flex items-baseline gap-1">
                        <TrendingUp className="w-4 h-4 text-accent" />
                        <span className="text-xl font-bold text-accent">{improvementPercent}%</span>
                      </div>
                    </div>
                  </div>

                  <p className="text-xs text-muted-foreground mt-3">{refactor.date}</p>
                </div>

                <ChevronDown
                  className={`w-5 h-5 text-muted-foreground flex-shrink-0 transition-transform ${
                    isExpanded ? "rotate-180" : ""
                  }`}
                />
              </div>
            </button>

            {/* Expanded View */}
            {isExpanded && (
              <div className="border-t border-border/30 bg-background/40 p-6 space-y-6">
                {/* Code Comparison */}
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                  {/* Before Code */}
                  <div>
                    <div className="flex items-center gap-2 mb-3">
                      <div className="w-3 h-3 rounded-full bg-red-500/40" />
                      <span className="text-sm font-semibold text-foreground">Original Code</span>
                    </div>
                    <pre className="bg-background/60 border border-border/50 rounded-lg p-4 text-xs text-foreground overflow-x-auto font-mono">
                      <code>{refactor.codeSnippet.before}</code>
                    </pre>
                  </div>

                  {/* After Code */}
                  <div>
                    <div className="flex items-center gap-2 mb-3">
                      <div className="w-3 h-3 rounded-full bg-accent/60" />
                      <span className="text-sm font-semibold text-foreground">Refactored Code</span>
                    </div>
                    <pre className="bg-background/60 border border-border/50 rounded-lg p-4 text-xs text-foreground overflow-x-auto font-mono">
                      <code>{refactor.codeSnippet.after}</code>
                    </pre>
                  </div>
                </div>

                {/* Performance Summary */}
                <div className="bg-accent/5 border border-accent/20 rounded-lg p-4">
                  <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
                    <div>
                      <p className="text-xs text-muted-foreground mb-1">Time Saved per Call</p>
                      <p className="text-lg font-bold text-accent">
                        {refactor.originalTime - refactor.optimizedTime}ms
                      </p>
                    </div>
                    <div>
                      <p className="text-xs text-muted-foreground mb-1">Performance Gain</p>
                      <p className="text-lg font-bold text-accent">{improvementPercent}%</p>
                    </div>
                    <div>
                      <p className="text-xs text-muted-foreground mb-1">Estimated Annual Savings</p>
                      <p className="text-lg font-bold text-accent">412 hours</p>
                    </div>
                  </div>
                </div>

                {/* Summary */}
                <div className="space-y-2 text-sm">
                  <p className="text-foreground font-semibold">What Changed</p>
                  <ul className="list-disc list-inside space-y-1 text-muted-foreground">
                    <li>Removed N+1 query pattern</li>
                    <li>Optimized database indexes</li>
                    <li>Implemented proper query batching</li>
                  </ul>
                </div>

                <div className="flex gap-3 pt-4">
                  <Button size="sm" className="bg-accent/20 text-accent hover:bg-accent/30">
                    <Clock className="w-4 h-4 mr-2" />
                    View Full Details
                  </Button>
                  <Button size="sm" variant="outline" className="border-border/50 bg-transparent">
                    Revert Changes
                  </Button>
                </div>
              </div>
            )}
          </Card>
        )
      })}
    </div>
  )
}
