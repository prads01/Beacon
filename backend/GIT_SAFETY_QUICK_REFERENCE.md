# Git Safety - Quick Reference Card

## ✅ Your .env is Protected!

### Before EVERY commit:
```bash
# 1. Check status
git status

# 2. Verify .env is NOT shown
# ✅ If .env appears: STOP! Something is wrong with .gitignore
# ✅ If .env does NOT appear: Safe to continue

# 3. Review changes
git diff

# 4. Commit safely
git add .
git commit -m "your message"
git push
```

---

## 🔒 Files That Are Protected (Never Committed)

```
.env                           ← Your API keys and secrets
firebase-service-account.json  ← Firebase private key
*.db, *.sqlite                 ← Database files
*.log                          ← Log files
```

---

## ✅ Files That Are Safe to Commit

```
.env.example                   ← Template (no real values)
.gitignore                     ← Protection rules
*.py                           ← All Python code
*.md                           ← Documentation
```

---

## 🆘 Emergency: "I committed .env!"

### If you HAVEN'T pushed yet:
```bash
# Remove .env from the commit
git rm --cached .env
git commit --amend -m "Remove .env"

# Now safe to push
git push
```

### If you ALREADY pushed:
**🚨 IMMEDIATELY rotate all secrets:**

1. **Anthropic API**: https://console.anthropic.com/settings/keys
   - Delete old key
   - Create new key
   - Update `.env`

2. **GitHub OAuth**: https://github.com/settings/developers
   - Open your OAuth app
   - Regenerate client secret
   - Update `.env`

3. **Firebase**: https://console.firebase.google.com/
   - Project Settings → Service Accounts
   - Generate new private key
   - Replace `firebase-service-account.json`
   - Update `.env`

4. **JWT Secret**:
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   # Copy output to .env
   ```

---

## 🧪 Quick Test: "Are my secrets safe?"

```bash
cd c:/Beacon/backend

# Test 1: Is .env ignored?
git check-ignore .env
# ✅ Should output: .env

# Test 2: Is .env tracked?
git ls-files | grep ".env$"
# ✅ Should output: nothing (or only .env.example)

# Test 3: What will be committed?
git status
# ✅ .env should NOT appear in the list
```

---

## 💡 Remember

**GREEN = Safe to commit**
- Code files (.py, .js, .ts)
- Documentation (.md)
- Configuration templates (.env.example)
- .gitignore file

**RED = Never commit**
- .env file
- firebase-service-account.json
- Any file with API keys or passwords
- Database files (.db, .sqlite)

---

## 📞 Quick Commands

```bash
# See what's protected by .gitignore
git check-ignore -v .env firebase-service-account.json

# See what's tracked by Git
git ls-files

# See what changed
git diff

# See what will be committed
git status

# Undo last commit (before push)
git reset --soft HEAD~1
```

---

**Your setup is secure! ✅**

Just remember: `git status` before every commit!
