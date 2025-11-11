"use client"

import { useState } from "react"
import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { CheckCircle2, Circle, Trash2, Plus } from "lucide-react"
import { ScrollAnimatedCard } from "@/components/scroll-animated-card"

interface Todo {
  id: string
  title: string
  description: string
  completed: boolean
  priority: "high" | "medium" | "low"
  source: "user" | "beacon"
}

interface TodoListProps {
  projectData: any
}

export function TodoList({ projectData }: TodoListProps) {
  const [todos, setTodos] = useState<Todo[]>(projectData.todos)

  const toggleTodo = (id: string) => {
    setTodos(todos.map((todo) => (todo.id === id ? { ...todo, completed: !todo.completed } : todo)))
  }

  const deleteTodo = (id: string) => {
    setTodos(todos.filter((todo) => todo.id !== id))
  }

  const completedCount = todos.filter((t) => t.completed).length
  const completionRate = Math.round((completedCount / todos.length) * 100)

  const activeTodos = todos.filter((t) => !t.completed)
  const completedTodos = todos.filter((t) => t.completed)

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case "high":
        return "bg-red-500/10 text-red-600 dark:text-red-400"
      case "medium":
        return "bg-yellow-500/10 text-yellow-600 dark:text-yellow-400"
      case "low":
        return "bg-green-500/10 text-green-600 dark:text-green-400"
      default:
        return ""
    }
  }

  return (
    <ScrollAnimatedCard>
      <Card className="border border-border/50 bg-card/50">
        <div className="p-6">
          <div className="flex items-center justify-between mb-6">
            <div>
              <h2 className="text-xl font-semibold text-foreground">Todo List</h2>
              <p className="text-xs text-muted-foreground mt-1">
                {completedCount} of {todos.length} completed
              </p>
            </div>
            <Button size="sm" className="bg-accent/20 text-accent hover:bg-accent/30 border border-accent/30">
              <Plus className="w-4 h-4 mr-1" />
              Add Task
            </Button>
          </div>

          <div className="mb-6">
            <div className="w-full bg-background/40 rounded-full h-2 overflow-hidden">
              <div className="bg-accent h-full transition-all duration-300" style={{ width: `${completionRate}%` }} />
            </div>
            <p className="text-xs text-muted-foreground mt-2">{completionRate}% complete</p>
          </div>

          {activeTodos.length > 0 && (
            <div className="space-y-2 mb-6">
              {activeTodos.map((todo) => (
                <div
                  key={todo.id}
                  className="group flex items-start gap-3 p-3 rounded-lg bg-background/30 hover:bg-background/60 transition-colors"
                >
                  <button
                    onClick={() => toggleTodo(todo.id)}
                    className="mt-1 flex-shrink-0 text-muted-foreground hover:text-accent transition-colors"
                  >
                    <Circle className="w-5 h-5" />
                  </button>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-foreground">{todo.title}</p>
                    <p className="text-xs text-muted-foreground mt-0.5">{todo.description}</p>
                    <div className="flex items-center gap-2 mt-2">
                      <Badge variant="secondary" className={`text-xs ${getPriorityColor(todo.priority)}`}>
                        {todo.priority}
                      </Badge>
                      <Badge variant="outline" className="text-xs">
                        {todo.source === "beacon" ? "🤖 Beacon" : "👤 You"}
                      </Badge>
                    </div>
                  </div>
                  <button
                    onClick={() => deleteTodo(todo.id)}
                    className="opacity-0 group-hover:opacity-100 flex-shrink-0 text-muted-foreground hover:text-destructive transition-colors p-1"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              ))}
            </div>
          )}

          {completedTodos.length > 0 && (
            <div className="space-y-2">
              <button className="text-xs font-medium text-muted-foreground hover:text-foreground transition-colors flex items-center gap-1">
                {completedTodos.length} Completed
              </button>
              <div className="space-y-2">
                {completedTodos.map((todo) => (
                  <div
                    key={todo.id}
                    className="group flex items-start gap-3 p-3 rounded-lg bg-background/20 opacity-60 hover:opacity-100 transition-opacity"
                  >
                    <button onClick={() => toggleTodo(todo.id)} className="mt-1 flex-shrink-0 text-accent">
                      <CheckCircle2 className="w-5 h-5" />
                    </button>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm text-foreground line-through">{todo.title}</p>
                    </div>
                    <button
                      onClick={() => deleteTodo(todo.id)}
                      className="opacity-0 group-hover:opacity-100 flex-shrink-0 text-muted-foreground hover:text-destructive transition-colors p-1"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </Card>
    </ScrollAnimatedCard>
  )
}
