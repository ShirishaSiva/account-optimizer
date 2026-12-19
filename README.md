# Cloud Cost Advisor

A local, read-only cloud cost advisor with a professional Streamlit dashboard. It currently supports a sample-data demo and a first live AWS analysis workflow. The live workflow inspects running EC2 instances, daily CPU utilization, and unattached EBS volumes, then suggests what an operator should review.

The app does **not** stop, resize, snapshot, or delete cloud resources. It does not ask for or store AWS access keys. The AWS SDK uses the normal local credential chain (profile, environment, or an assigned role).

## Features

- Prioritized recommendations with evidence and confidence labels.
- Sample demo mode that works without any cloud account.
- Optional AWS read-only scan for one region at a time.
- EC2 CPU metrics over a selected 7, 14, or 30 day window.
- Detection of available (unattached) EBS volumes.
- Human review guidance and clear warnings about missing pricing or workload context.
- Agent-style panel for explaining the currently displayed recommendations.

### Current limitations

- AWS only; Google Cloud and Azure connectors are not implemented yet.
- One AWS region is scanned per analysis. Repeat for additional regions.
- AWS findings intentionally do not claim savings values. Instance pricing, EBS pricing by region/type, memory utilization, commitments, and workload requirements need additional evidence before reliable estimates can be computed.
- CloudWatch returns daily CPU datapoints; low CPU alone is not proof a resource is safe to change.
- The advisor panel currently uses simple local rules, not a hosted language model.

## Requirements

- Python 3.10 or newer.
- For AWS live analysis: an AWS account and an identity configured locally with read-only access.

## Run locally on Windows PowerShell

From the repository folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

If the `py` launcher is unavailable, use `python` to create the virtual environment. If script activation is blocked, call the environment interpreter directly:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local URL Streamlit prints in the terminal. Stop the server with **Ctrl+C** in that terminal.

## Use the sample demo

1. Start the app using the commands above.
2. Keep **Demo data** selected in the left sidebar.
3. Review the illustrative recommendations, filters, and advisor panel.

Demo savings figures are examples only and are not read from a cloud account.

## Connect an AWS account for read-only analysis

### 1. Configure AWS credentials outside the app

Install and configure the AWS CLI, or use another AWS SDK credential method supported by boto3. For a local profile, for example:

```powershell
aws configure --profile cost-readonly
aws sts get-caller-identity --profile cost-readonly
```

Enter credentials only into the AWS CLI or your approved credential manager. Do not paste access keys into the app, commit them, or put them in `.streamlit/secrets.toml`.

For production or team use, prefer AWS IAM Identity Center or an assumed role with temporary credentials. Grant only the read actions needed for the scan. Example IAM policy for the current feature set:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["sts:GetCallerIdentity"],
      "Resource": "*"
    },
    {
      "Effect": "Allow",
      "Action": ["ec2:DescribeInstances", "ec2:DescribeVolumes"],
      "Resource": "*"
    },
    {
      "Effect": "Allow",
      "Action": ["cloudwatch:GetMetricStatistics"],
      "Resource": "*"
    }
  ]
}
```

These permissions allow inventory and metrics reads only. They do not grant resource modification. Review the policy against your organization's requirements before use.

### 2. Start the app under the same Windows user

The app uses boto3's standard credential chain. Its AWS account access is the same identity available to the process running Streamlit. If the profile is named `default`, leave the profile field blank. Otherwise enter the configured profile name in the sidebar.

### 3. Run an analysis

1. Select **AWS · Read-only** in the provider list.
2. Enter the profile name if needed, choose an AWS region, and select a metrics window.
3. Click **Analyze AWS region**.
4. Review the account ID and scan summary, then inspect each finding's evidence and suggested checks.

The first scan makes read-only calls to AWS STS, EC2, and CloudWatch. It analyzes running EC2 instances and unattached EBS volumes in the selected region. Run it again for each region you want to review.

## Data handling

- No cloud credentials are requested in the interface or saved by this application.
- The app makes read-only AWS API requests when the AWS scan button is pressed.
- Scan results are held in the local Streamlit session state while the session is active.
- Do not deploy this prototype as a multi-user service with shared credentials. A hosted version needs per-user identity isolation, authentication, audit logging, and secure credential delegation first.

## Deploying

The demo can be deployed to a Streamlit-compatible host from GitHub. For **demo mode**, no cloud credentials are needed. Do not add personal AWS keys as shared deployment secrets. To offer live analysis in a hosted service, first implement a secure per-user AWS role-assumption flow and review the deployment security model.

## Development

Provider integrations are in `src/providers/`; transparent recommendation rules are in `src/advisor/`. Keep provider access read-only and keep savings calculation separate from AI-generated explanations.

## Roadmap

1. Add pricing-backed estimates and broader evidence (memory, network, schedules, billing).
2. Add Google Cloud and Azure read-only providers.
3. Add authenticated multi-account connection management and exportable reports.
4. Add optional, explicitly approved remediation only after audit and rollback controls exist.
