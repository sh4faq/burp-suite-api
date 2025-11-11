# GitHub Setup Instructions

## Create GitHub Repo (Manual)

1. **Go to GitHub**: https://github.com/new

2. **Repository settings**:
   - Repository name: `burp-suite-api`
   - Description: `Complete REST API for Burp Suite automation. Control Repeater, Intruder, Decoder, Scope, and Settings programmatically.`
   - Public repository
   - Don't initialize with README (we already have one)

3. **Push to GitHub**:

```bash
cd "c:\Users\hamze\Desktop\vscode-projects\burp-api"

git remote add origin https://github.com/YOUR_USERNAME/burp-suite-api.git
git branch -M main
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username.

## Or Use GitHub Desktop

1. Open GitHub Desktop
2. File → Add Local Repository
3. Choose: `c:\Users\hamze\Desktop\vscode-projects\burp-api`
4. Click "Publish repository"
5. Name: `burp-suite-api`
6. Make sure "Keep this code private" is UNCHECKED (public repo)
7. Click "Publish Repository"

Done!

## Repo Structure

```
burp-suite-api/
├── .gitignore              # Git ignore file
├── README.md               # Main documentation
├── API_DOCUMENTATION.md    # API reference
├── burp_full_access.py     # Main Burp extension
└── demo_full_control.py    # Demo/test script
```

Clean and simple!
