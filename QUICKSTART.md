# Quick Start Guide

## 1. Push to GitHub

```bash
cd ~/cicd_flow
git init
git add .
git commit -m "Initial commit: CI/CD setup for Streamlit deployment"
git remote add origin git@github.com:anuragag/Testing.git
git branch -M main
git push -u origin main
```

## 2. Set up Snowflake Service Users

Go to https://github.com/anuragag/Testing and copy the SQL commands below to run in Snowflake:

### Staging User:
```sql
CREATE USER svc_github_staging
TYPE = SERVICE
WORKLOAD_IDENTITY = (
  TYPE = OIDC
  ISSUER = 'https://token.actions.githubusercontent.com'
  SUBJECT = 'repo:anuragag/Testing:environment:staging'
);

GRANT ROLE <staging_role> TO USER svc_github_staging;
GRANT USAGE ON DATABASE <staging_database> TO ROLE <staging_role>;
GRANT USAGE ON SCHEMA <staging_database>.<staging_schema> TO ROLE <staging_role>;
GRANT CREATE STREAMLIT ON SCHEMA <staging_database>.<staging_schema> TO ROLE <staging_role>;
GRANT USAGE ON WAREHOUSE <staging_warehouse> TO ROLE <staging_role>;
```

### Production User:
```sql
CREATE USER svc_github_production
TYPE = SERVICE
WORKLOAD_IDENTITY = (
  TYPE = OIDC
  ISSUER = 'https://token.actions.githubusercontent.com'
  SUBJECT = 'repo:anuragag/Testing:environment:production'
);

GRANT ROLE <prod_role> TO USER svc_github_production;
GRANT USAGE ON DATABASE <prod_database> TO ROLE <prod_role>;
GRANT USAGE ON SCHEMA <prod_database>.<prod_schema> TO ROLE <prod_role>;
GRANT CREATE STREAMLIT ON SCHEMA <prod_database>.<prod_schema> TO ROLE <prod_role>;
GRANT USAGE ON WAREHOUSE <prod_warehouse> TO ROLE <prod_role>;
```

## 3. Configure GitHub

### Create Environments
https://github.com/anuragag/Testing/settings/environments
- Create `staging` environment
- Create `production` environment (enable required reviewers)

### Add Secret
https://github.com/anuragag/Testing/settings/secrets/actions
- `SNOWFLAKE_ACCOUNT` = your account identifier (e.g., `abc12345.us-east-1`)

### Add Variables
https://github.com/anuragag/Testing/settings/variables/actions

**Staging:**
- `SNOWFLAKE_STAGING_USER` = `svc_github_staging`
- `SNOWFLAKE_STAGING_DATABASE` = your staging database
- `SNOWFLAKE_STAGING_SCHEMA` = your staging schema
- `SNOWFLAKE_STAGING_WAREHOUSE` = your staging warehouse
- `SNOWFLAKE_STAGING_ROLE` = your staging role

**Production:**
- `SNOWFLAKE_PROD_USER` = `svc_github_production`
- `SNOWFLAKE_PROD_DATABASE` = your production database
- `SNOWFLAKE_PROD_SCHEMA` = your production schema
- `SNOWFLAKE_PROD_WAREHOUSE` = your production warehouse
- `SNOWFLAKE_PROD_ROLE` = your production role

## 4. Test

Create a pull request or push to main branch to trigger the workflow!

View workflow runs: https://github.com/anuragag/Testing/actions

---

For detailed instructions, see [CICD_SETUP.md](CICD_SETUP.md)
