# GitHub Repository Integration Guide

This guide explains how to connect Beacon to analyze real GitHub repositories instead of using mock data.

## 🎯 Overview

With GitHub integration, Beacon can analyze your actual repositories to provide:
- **Real Metrics**: Actual code quality and performance data from your repos
- **Skills Analysis**: Language proficiency based on your actual code
- **Architecture Visualization**: Real dependency graphs from your codebase
- **Benchmarks**: Actual performance metrics from your projects
- **AI Suggestions**: Context-aware refactoring based on your code

## 📋 Setup Steps

### 1. Configure GitHub OAuth

#### A. Create GitHub OAuth App

1. Go to https://github.com/settings/developers
2. Click "New OAuth App"
3. Fill in details:
   - **Application name**: Beacon (or your choice)
   - **Homepage URL**: `http://localhost:3000`
   - **Authorization callback URL**: `http://localhost:3000/auth/callback`
4. Click "Register application"
5. Copy the **Client ID**
6. Generate a **Client Secret** and copy it

#### B. Configure Frontend

Add to `web/.env.local`:
```bash
NEXT_PUBLIC_GITHUB_CLIENT_ID=your_github_client_id_here
```

#### C. Configure Backend

Add to `backend/.env`:
```bash
GITHUB_CLIENT_ID=your_github_client_id_here
GITHUB_CLIENT_SECRET=your_github_client_secret_here
GITHUB_REDIRECT_URI=http://localhost:3000/auth/callback
```

### 2. Create GitHub OAuth Callback Handler

Create `web/app/auth/callback/page.tsx`:

```tsx
"use client"

import { useEffect } from 'react'
import { useRouter, useSearchParams } from 'next/navigation'
import { LoadingSpinner } from '@/components/loading-skeleton'

export default function AuthCallback() {
  const router = useRouter()
  const searchParams = useSearchParams()

  useEffect(() => {
    const code = searchParams.get('code')

    if (code) {
      // Exchange code for access token
      fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/auth/github/callback?code=${code}`)
        .then(res => res.json())
        .then(data => {
          // Store GitHub token
          localStorage.setItem('github_token', data.access_token)

          // Store user info if needed
          if (data.user) {
            localStorage.setItem('github_user', JSON.stringify(data.user))
          }

          // Redirect to projects page
          router.push('/projects')
        })
        .catch(err => {
          console.error('GitHub auth failed:', err)
          router.push('/login?error=github_auth_failed')
        })
    } else {
      router.push('/login?error=no_code')
    }
  }, [searchParams, router])

  return (
    <div className="min-h-screen flex items-center justify-center">
      <div className="text-center">
        <LoadingSpinner size="lg" />
        <p className="mt-4 text-muted-foreground">
          Connecting to GitHub...
        </p>
      </div>
    </div>
  )
}
```

### 3. Add Backend GitHub OAuth Endpoint

Add to `backend/app/routers/auth.py`:

```python
import httpx
from fastapi import HTTPException

@router.get("/github/callback")
async def github_callback(code: str):
    """Handle GitHub OAuth callback"""
    try:
        # Exchange code for access token
        async with httpx.AsyncClient() as client:
            token_response = await client.post(
                "https://github.com/login/oauth/access_token",
                headers={"Accept": "application/json"},
                data={
                    "client_id": os.getenv("GITHUB_CLIENT_ID"),
                    "client_secret": os.getenv("GITHUB_CLIENT_SECRET"),
                    "code": code,
                    "redirect_uri": os.getenv("GITHUB_REDIRECT_URI"),
                }
            )

            token_data = token_response.json()

            if "access_token" not in token_data:
                raise HTTPException(status_code=400, detail="Failed to get access token")

            access_token = token_data["access_token"]

            # Get user info
            user_response = await client.get(
                "https://api.github.com/user",
                headers={
                    "Authorization": f"Bearer {access_token}",
                    "Accept": "application/json"
                }
            )

            github_user = user_response.json()

            return {
                "access_token": access_token,
                "user": github_user
            }

    except Exception as e:
        logger.error(f"GitHub OAuth error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
```

## 🔌 Component Integration

### How Components Use GitHub Data

#### 1. **ProjectSummary** - Real Repository Metrics

```tsx
// web/components/dashboard/project-summary.tsx
import { useEffect, useState } from 'react'
import { githubClient, GitHubRepo } from '@/lib/github-client'

export function ProjectSummary() {
  const [repo, setRepo] = useState<GitHubRepo | null>(null)

  useEffect(() => {
    // Get selected repository from localStorage
    const storedRepo = localStorage.getItem('selected_repo')
    if (storedRepo) {
      setRepo(JSON.parse(storedRepo))

      // Fetch real language stats
      const repoData = JSON.parse(storedRepo)
      const [owner, name] = repoData.full_name.split('/')

      githubClient.getRepoLanguages(owner, name)
        .then(languages => {
          // Use real language data
          console.log('Languages:', languages)
        })
    }
  }, [])

  // Use repo data...
}
```

#### 2. **Skills Components** - Analyze Real Code

The backend analyzes the actual repository code:

```python
# backend/app/routers/skills.py

@router.post("/analyze")
async def analyze_skills(project_id: str, github_url: str):
    """Analyze skills from GitHub repository"""

    # Parse GitHub URL
    owner, repo = parse_github_url(github_url)

    # Get repository languages
    languages = await github_api.get_languages(owner, repo)

    # Get file structure
    tree = await github_api.get_tree(owner, repo)

    # Analyze frameworks/libraries
    frameworks = detect_frameworks(tree)

    # Calculate proficiency scores
    total_bytes = sum(languages.values())
    skills = []

    for lang, bytes_count in languages.items():
        proficiency = (bytes_count / total_bytes) * 100
        skills.append({
            "name": lang,
            "category": "language",
            "proficiency_score": proficiency,
            "total_lines": bytes_count // 50  # Rough estimate
        })

    # Save to database
    await db.save_skills(project_id, skills)

    return {"skills": skills}
```

#### 3. **Architecture Visualization** - Real Dependency Graph

```python
# backend/app/routers/architecture.py

@router.post("/analyze")
async def analyze_architecture(project_id: str, repo_path: str):
    """Generate architecture from GitHub repository"""

    owner, repo = parse_github_url(repo_path)

    # Get repository tree
    tree = await github_api.get_tree(owner, repo)

    # Parse imports/dependencies
    dependencies = {}
    components = []

    for file in tree:
        if file.type == "blob":
            # Get file content
            content = await github_api.get_file_content(owner, repo, file.path)

            # Parse imports (language-specific)
            imports = parse_imports(content, file.path)
            dependencies[file.path] = imports

            # Identify components
            component = identify_component(file.path, content)
            if component:
                components.append(component)

    # Build dependency graph
    graph = build_dependency_graph(dependencies, components)

    # Generate mermaid diagram
    mermaid_code = generate_mermaid_diagram(graph)

    await db.save_architecture(project_id, {
        "components": components,
        "dependencies": dependencies,
        "diagram": mermaid_code
    })

    return {"architecture": graph, "diagram": mermaid_code}
```

#### 4. **Benchmarks** - Real Performance Metrics

```python
# backend/app/routers/benchmarks.py

@router.post("/analyze-repo")
async def analyze_repo_performance(project_id: str, github_url: str):
    """Analyze performance of functions in GitHub repository"""

    owner, repo = parse_github_url(github_url)

    # Get all code files
    tree = await github_api.get_tree(owner, repo)
    code_files = [f for f in tree if is_code_file(f.path)]

    benchmarks = []

    for file in code_files:
        content = await github_api.get_file_content(owner, repo, file.path)

        # Extract functions
        functions = extract_functions(content, file.path)

        for func in functions:
            # Analyze complexity
            complexity = analyze_complexity(func.code)

            # Estimate performance impact
            performance_score = estimate_performance(complexity)

            benchmarks.append({
                "file_path": file.path,
                "function_name": func.name,
                "complexity": complexity,
                "performance_score": performance_score,
                "suggestions": generate_suggestions(func.code, complexity)
            })

    await db.save_benchmarks(project_id, benchmarks)

    return {"benchmarks": benchmarks}
```

#### 5. **TodoList** - Generate from Code Analysis

```python
# backend/app/routers/dashboard.py

@router.post("/generate-todos")
async def generate_todos_from_repo(project_id: str):
    """Generate todos from code analysis"""

    # Get project
    project = await db.get_project(project_id)

    # Analyze code issues
    issues = await code_analyzer.analyze(project.github_url)

    todos = []

    for issue in issues:
        todo = {
            "title": issue.title,
            "description": issue.description,
            "priority": issue.severity,
            "source": "beacon",  # AI-generated
            "project_id": project_id,
            "file_path": issue.file_path,
            "line_number": issue.line_number
        }
        todos.append(todo)

    await db.create_todos(todos)

    return {"todos": todos}
```

## 🔄 Complete Data Flow

```
1. User connects GitHub account
   ├─→ GitHub OAuth flow
   └─→ Store access token

2. User selects repository
   ├─→ Fetch repo list from GitHub API
   ├─→ Display in RepositorySelector
   ├─→ User clicks repo
   └─→ Store in localStorage

3. Backend analyzes repository
   ├─→ Fetch code from GitHub
   ├─→ Analyze languages (Skills)
   ├─→ Parse dependencies (Architecture)
   ├─→ Analyze complexity (Benchmarks)
   ├─→ Generate todos (Dashboard)
   └─→ Store in Firestore

4. Frontend displays real data
   ├─→ ProjectSummary: Real metrics
   ├─→ Skills: Actual language usage
   ├─→ Architecture: Real dependency graph
   ├─→ Benchmarks: Complexity analysis
   └─→ Todos: AI-generated tasks
```

## 📊 API Endpoints Needed

### Frontend → Backend

```typescript
// In web/lib/api-client.ts

async analyzeGitHubRepo(repoUrl: string, projectId: string) {
  return this.request('/api/analyze/github', {
    method: 'POST',
    body: JSON.stringify({ repo_url: repoUrl, project_id: projectId })
  })
}

async getRepoMetrics(projectId: string) {
  return this.request(`/api/projects/${projectId}/metrics`)
}

async getRepoArchitecture(projectId: string) {
  return this.request(`/api/architecture?project_id=${projectId}`)
}

async getRepoSkills(projectId: string) {
  return this.request(`/api/skills?project_id=${projectId}`)
}
```

### Backend → GitHub

```python
# In backend/app/services/github_service.py

class GitHubService:
    async def clone_repo(self, repo_url: str, temp_dir: str):
        """Clone repository for analysis"""
        # Use gitpython or subprocess

    async def analyze_codebase(self, repo_path: str):
        """Analyze local codebase"""
        # Walk through files
        # Parse code
        # Extract metrics

    async def get_commit_history(self, owner: str, repo: str):
        """Get repository commit history"""
        # For tracking changes over time
```

## 🚀 Quick Start

1. **Setup GitHub OAuth** (see section 1 above)

2. **Login and connect GitHub**:
   - Click "Sign in with GitHub" on login page
   - Authorize Beacon

3. **Select repository**:
   - Go to Projects page
   - Click on any repository
   - Beacon will analyze it

4. **View real data**:
   - Dashboard shows repository metrics
   - Skills page shows language breakdown
   - Architecture shows dependency graph
   - Benchmarks show complexity analysis

## 🔧 Environment Variables

```bash
# Frontend (.env.local)
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_GITHUB_CLIENT_ID=your_client_id

# Backend (.env)
GITHUB_CLIENT_ID=your_client_id
GITHUB_CLIENT_SECRET=your_client_secret
GITHUB_REDIRECT_URI=http://localhost:3000/auth/callback
ANTHROPIC_API_KEY=your_anthropic_key
```

## 📝 Next Steps

1. **Implement OAuth callback** - Handle GitHub authentication
2. **Add repository analysis** - Backend code to analyze GitHub repos
3. **Update components** - Connect all components to use real data
4. **Add caching** - Cache GitHub API responses
5. **Add webhooks** - Auto-update on repo changes

## 🎯 Benefits of GitHub Integration

✅ **Real Metrics** - Actual data from your repositories
✅ **Accurate Skills** - Based on real code you've written
✅ **Live Updates** - Refresh as you push changes
✅ **No Mocks** - Everything is real and meaningful
✅ **AI Context** - Claude analyzes your actual code
✅ **Team Insights** - Analyze org repositories

## 🔒 Security Notes

- Never commit GitHub tokens to Git
- Use environment variables for secrets
- Limit OAuth scopes to minimum required
- Validate all GitHub API responses
- Rate limit API calls
- Use webhooks instead of polling when possible

---

**Ready to analyze real repositories!** 🚀
