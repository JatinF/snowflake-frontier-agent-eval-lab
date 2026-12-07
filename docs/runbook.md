# Runbook

Local API:

```powershell
.\.venv\Scripts\python.exe -m frontier_lab --host 127.0.0.1 --port 8771
```

Ask with `Authorization: Bearer lab-analyst`. Approve with `lab-approver`.

Do not run `snow sql` or Terraform apply without an account, a cost limit, and a manual approval. CI must not deploy to Snowflake.
