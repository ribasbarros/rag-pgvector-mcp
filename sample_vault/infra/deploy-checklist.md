# Deploy checklist

Before a production deploy: tests green, database migration reviewed and backwards compatible,
feature flag created for risky changes, rollback command written in the pull request.
After the deploy: watch error rate and p95 latency for 30 minutes and keep the previous image tag
available. Deploys are not done on Fridays after 3 pm.
