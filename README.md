# Streamlit CI/CD with GitHub Actions and Snowflake

A complete CI/CD pipeline for deploying Streamlit apps to Snowflake using GitHub Actions with OIDC authentication.

**Repository**: git@github.com:anuragag/Testing.git

## 🚀 Quick Start

See [QUICKSTART.md](QUICKSTART.md) for step-by-step commands, or follow these steps:

1. **Push to GitHub**: `git init && git add . && git commit -m "Initial commit" && git remote add origin git@github.com:anuragag/Testing.git && git push -u origin main`
2. **Configure Snowflake**: Create service users with OIDC workload identity
3. **Set up GitHub**: Configure environments, secrets, and variables at https://github.com/anuragag/Testing/settings
4. **Test**: Create a PR or push to main to trigger the workflow

## 📁 Project Structure

```
cicd_flow/
├── .github/
│   └── workflows/
│       └── streamlit-deploy.yml    # GitHub Actions workflow
├── streamlit_app/
│   ├── streamlit_app.py            # Main Streamlit application
│   ├── requirements.txt            # Python dependencies
│   └── tests/
│       └── test_app.py             # Automated tests
├── CICD_SETUP.md                   # Detailed setup guide
└── README.md                       # This file
```

## ✨ Features

- **OIDC Authentication**: No credentials stored in GitHub - uses Workload Identity Federation
- **Automated Testing**: Runs tests on every PR and push
- **Multi-Environment**: Separate staging and production deployments
- **Manual Approval**: Production deployments require explicit approval
- **PR Comments**: Automatically comments on PRs with staging deployment URLs

## 🔧 Workflow Overview

### On Pull Request:
1. ✅ Run automated tests
2. ✅ Deploy to staging
3. ✅ Comment on PR with staging URL

### On Push to Main:
1. ✅ Run automated tests
2. ✅ Deploy to staging
3. ⏸️ Wait for manual approval
4. ✅ Deploy to production

## 📋 Prerequisites

- Snowflake account with admin privileges
- GitHub repository with admin access
- Basic understanding of Git, GitHub Actions, and Streamlit

## 🔐 Security

This setup uses:
- **OIDC authentication** - No private keys stored in GitHub
- **GitHub Environments** - Protected production environment with reviewers
- **Least privilege** - Service users with minimal required permissions
- **Audit trail** - All deployments tracked in Snowflake

## 📚 Documentation

- [Complete Setup Guide](CICD_SETUP.md) - Step-by-step instructions
- [Snowflake CLI Docs](https://docs.snowflake.com/en/developer-guide/snowflake-cli-v2/index)
- [GitHub Actions OIDC](https://docs.github.com/en/actions/deployment/security-hardening-your-deployments/about-security-hardening-with-openid-connect)

## 🐛 Troubleshooting

See the [Troubleshooting section](CICD_SETUP.md#troubleshooting) in the setup guide.

## 🤝 Contributing

Feel free to customize this workflow for your specific needs!

## 📝 License

This project is provided as-is for educational and demonstration purposes.
