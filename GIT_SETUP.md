# Git Setup Guide

Follow these steps to upload your project to GitHub:

## 1. Initialize Git Repository

```bash
git init
```

## 2. Add All Files

```bash
git add .
```

## 3. Create Initial Commit

```bash
git commit -m "Initial commit: Sleeper Bus Booking System"
```

## 4. Create GitHub Repository

1. Go to https://github.com
2. Click the "+" icon in the top right
3. Select "New repository"
4. Name your repository (e.g., "sleeper-bus-booking")
5. Choose public or private
6. **DO NOT** initialize with README (we already have one)
7. Click "Create repository"

## 5. Link to GitHub

Replace `YOUR_USERNAME` and `YOUR_REPO_NAME` with your actual GitHub username and repository name:

```bash
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
```

## 6. Push to GitHub

```bash
git branch -M main
git push -u origin main
```

## Done! 🎉

Your project is now on GitHub!

## Future Updates

To push future changes:

```bash
git add .
git commit -m "Your commit message"
git push
```

## Files That Will Be Ignored

The following files/folders are automatically ignored (see `.gitignore`):
- `*.db` - Database files
- `*.pyc`, `__pycache__/` - Python bytecode
- `.env` - Environment variables
- `htmlcov/`, `.hypothesis/` - Test artifacts
- `.kiro/` - Development specs
- `*.bat`, `*.sh` - Local scripts
- `models/*.pkl` - ML model files (too large)

## Note

After pushing, you can delete this `GIT_SETUP.md` file if you want:
```bash
git rm GIT_SETUP.md
git commit -m "Remove setup guide"
git push
```
