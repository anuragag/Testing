# CI/CD Setup Guide: GitHub Actions + Snowflake with OIDC

This guide will help you set up a CI/CD pipeline that deploys Streamlit apps to Snowflake using GitHub Actions and OIDC authentication (no stored credentials!).

## Architecture Overview

- **Testing**: Automated tests run on every PR and push
- **Staging Deployment**: Auto-deploy to staging environment
- **Production Deployment**: Requires manual approval via GitHub environment protection
- **Authentication**: OIDC (Workload Identity Federation) - no private keys stored in GitHub

## Prerequisites

- Snowflake account with appropriate privileges
- GitHub repository with admin access
- Snowflake CLI 3.11.0+ support
- A Streamlit app in `streamlit_app/` directory

## Step 0: Push to GitHub Repository

First, initialize and push this project to your GitHub repository:

```bash
cd ~/cicd_flow
git init
git add .
git commit -m "Initial commit: CI/CD setup for Streamlit deployment"
git remote add origin git@github.com:anuragag/Testing.git
git branch -M main
git push -u origin main
```

## Step 1: Configure GitHub Environments

1. Go to https://github.com/anuragag/Testing/settings/environments
2. Create two environments:
   - `staging`
   - `production` (enable "Required reviewers" for manual approval)

## Step 2: Set Up Service Users in Snowflake

### For Staging Environment

```sql
-- Create service user for staging
CREATE USER svc_github_staging
TYPE = SERVICE
WORKLOAD_IDENTITY = (
  TYPE = OIDC
  ISSUER = 'https://token.actions.githubusercontent.com'
  SUBJECT = 'repo:anuragag/Testing:environment:staging'
);

-- Grant necessary privileges
GRANT ROLE <staging_role> TO USER svc_github_staging;
GRANT USAGE ON DATABASE <staging_database> TO ROLE <staging_role>;
GRANT USAGE ON SCHEMA <staging_database>.<staging_schema> TO ROLE <staging_role>;
GRANT CREATE STREAMLIT ON SCHEMA <staging_database>.<staging_schema> TO ROLE <staging_role>;
GRANT USAGE ON WAREHOUSE <staging_warehouse> TO ROLE <staging_role>;
```

### For Production Environment

```sql
-- Create service user for production
CREATE USER svc_github_production
TYPE = SERVICE
WORKLOAD_IDENTITY = (
  TYPE = OIDC
  ISSUER = 'https://token.actions.githubusercontent.com'
  SUBJECT = 'repo:anuragag/Testing:environment:production'
);

-- Grant necessary privileges
GRANT ROLE <prod_role> TO USER svc_github_production;
GRANT USAGE ON DATABASE <prod_database> TO ROLE <prod_role>;
GRANT USAGE ON SCHEMA <prod_database>.<prod_schema> TO ROLE <prod_role>;
GRANT CREATE STREAMLIT ON SCHEMA <prod_database>.<prod_schema> TO ROLE <prod_role>;
GRANT USAGE ON WAREHOUSE <prod_warehouse> TO ROLE <prod_role>;
```

**Repository**: `anuragag/Testing` (git@github.com:anuragag/Testing.git)

### Verify Subject Claim

You can verify the subject claim using the GitHub CLI:

```bash
# For staging
gh repo view anuragag/Testing --json nameWithOwner | jq -r '"repo:\(.nameWithOwner):environment:staging"'
# Output: repo:anuragag/Testing:environment:staging

# For production
gh repo view anuragag/Testing --json nameWithOwner | jq -r '"repo:\(.nameWithOwner):environment:production"'
# Output: repo:anuragag/Testing:environment:production
```

## Step 3: Configure GitHub Secrets and Variables

### Secrets (Settings → Secrets and variables → Actions → Secrets)

| Secret Name | Value | Description |
|------------|-------|-------------|
| `SNOWFLAKE_ACCOUNT` | `abc12345.us-east-1` | Your Snowflake account identifier |

### Variables (Settings → Secrets and variables → Actions → Variables)

#### For Staging Environment

| Variable Name | Value | Description |
|--------------|-------|-------------|
| `SNOWFLAKE_STAGING_USER` | `svc_github_staging` | Service user for staging |
| `SNOWFLAKE_STAGING_DATABASE` | `DEV_DB` | Staging database |
| `SNOWFLAKE_STAGING_SCHEMA` | `PUBLIC` | Staging schema |
| `SNOWFLAKE_STAGING_WAREHOUSE` | `DEV_WH` | Staging warehouse |
| `SNOWFLAKE_STAGING_ROLE` | `DEV_ROLE` | Staging role |

#### For Production Environment

| Variable Name | Value | Description |
|--------------|-------|-------------|
| `SNOWFLAKE_PROD_USER` | `svc_github_production` | Service user for production |
| `SNOWFLAKE_PROD_DATABASE` | `PROD_DB` | Production database |
| `SNOWFLAKE_PROD_SCHEMA` | `PUBLIC` | Production schema |
| `SNOWFLAKE_PROD_WAREHOUSE` | `PROD_WH` | Production warehouse |
| `SNOWFLAKE_PROD_ROLE` | `PROD_ROLE` | Production role |

## Step 4: Organize Your Repository

Your repository structure should look like this:

```
your-repo/
├── .github/
│   └── workflows/
│       └── streamlit-deploy.yml
├── streamlit_app/
│   ├── streamlit_app.py        # Main Streamlit app
│   ├── requirements.txt         # Python dependencies
│   ├── snowflake.yml           # Snowflake CLI config (optional)
│   └── tests/                  # Test files (optional)
│       └── test_app.py
└── README.md
```

### Example `streamlit_app/streamlit_app.py`

```python
import streamlit as st

st.title("Hello Snowflake!")
st.write("This app was deployed via GitHub Actions with OIDC!")
```

### Example `streamlit_app/requirements.txt`

```
streamlit>=1.28.0
snowflake-snowpark-python>=1.11.0
```

### Example `streamlit_app/tests/test_app.py`

```python
import pytest

def test_app_imports():
    """Test that the app file can be imported without errors"""
    import streamlit_app
    assert True

def test_requirements_exist():
    """Test that requirements.txt exists"""
    import os
    assert os.path.exists('streamlit_app/requirements.txt')
```

## Step 5: How It Works

### Workflow Triggers

1. **Pull Requests**: 
   - Tests run automatically
   - Deploys to staging for preview
   - Comments on PR with staging URL

2. **Push to Main**: 
   - Tests run
   - Deploys to staging
   - Waits for manual approval
   - Deploys to production

### Manual Approval for Production

When you push to `main`:
1. Tests and staging deployment complete automatically
2. GitHub pauses before production deployment
3. Go to **Actions** tab → Click on the workflow run
4. Click **Review deployments** button
5. Select **production** environment and click **Approve and deploy**

## Step 6: Testing the Setup

### Test OIDC Connection

Create a simple test workflow to verify OIDC authentication:

```yaml
name: Test OIDC Connection
on: workflow_dispatch

permissions:
  id-token: write
  contents: read

jobs:
  test:
    runs-on: ubuntu-latest
    environment: staging
    steps:
      - uses: actions/checkout@v4
      - uses: snowflakedb/snowflake-cli-action@v2.0
        with:
          cli-version: "3.11.0"
          use-oidc: true
      - name: Test connection
        env:
          SNOWFLAKE_ACCOUNT: ${{ secrets.SNOWFLAKE_ACCOUNT }}
          SNOWFLAKE_USER: ${{ vars.SNOWFLAKE_STAGING_USER }}
        run: snow connection test -x
```

## Troubleshooting

### Issue: "OIDC token validation failed"

**Solution**: Verify that the `SUBJECT` in your Snowflake service user exactly matches your GitHub environment. The subject must be:
```
repo:anuragag/Testing:environment:staging
repo:anuragag/Testing:environment:production
```

### Issue: "Permission denied to create STREAMLIT"

**Solution**: Grant the service user's role the necessary privileges:
```sql
GRANT CREATE STREAMLIT ON SCHEMA <database>.<schema> TO ROLE <role>;
```

### Issue: "Warehouse not found"

**Solution**: Verify the warehouse exists and grant usage:
```sql
GRANT USAGE ON WAREHOUSE <warehouse> TO ROLE <role>;
```

### Issue: "Tests not running"

**Solution**: Ensure you have a `streamlit_app/tests/` directory with test files. If you don't want tests, you can remove the test job from the workflow.

## Security Best Practices

1. ✅ **Use OIDC** - No credentials stored in GitHub
2. ✅ **Separate environments** - Different users for staging/production
3. ✅ **Principle of least privilege** - Grant only necessary permissions
4. ✅ **Manual approval** - Require approval for production deployments
5. ✅ **Audit logs** - Monitor deployments using Snowflake's audit trail

## Additional Resources

- [Snowflake CLI Documentation](https://docs.snowflake.com/en/developer-guide/snowflake-cli-v2/index)
- [GitHub Actions OIDC](https://docs.github.com/en/actions/deployment/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Snowflake WIF Documentation](https://docs.snowflake.com/en/user-guide/admin-security-fed-auth-use#workload-identity-federation)
- [Snowflake CLI Action](https://github.com/snowflakedb/snowflake-cli-action)

## Next Steps

1. Customize the workflow file for your specific needs
2. Add more comprehensive tests
3. Set up notifications (Slack, email, etc.)
4. Add deployment rollback procedures
5. Implement blue-green deployments for zero-downtime updates
