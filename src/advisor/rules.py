from dataclasses import dataclass

@dataclass
class Recommendation:
    title: str
    resource: str
    monthly_savings: float
    confidence: str
    evidence: str
    action: str

SAMPLE = [
    Recommendation("Right-size EC2 instance", "i-0a12demo (m5.2xlarge)", 184.20, "Medium", "Average CPU 8% over 30 days; confirm memory and peak workload before resizing.", "Review a smaller instance family in a maintenance window."),
    Recommendation("Review unattached EBS volume", "vol-0b34demo (500 GiB gp2)", 50.00, "High", "Volume is available and unattached; verify backup and retention needs.", "Snapshot if required, then remove through your normal change process."),
    Recommendation("Investigate idle instance", "i-0c56demo (t3.large)", 62.40, "Medium", "Low CPU and network activity during the sampled period.", "Confirm owner, schedule, and dependencies before stopping."),
]

def recommendations():
    return sorted(SAMPLE, key=lambda x: x.monthly_savings, reverse=True)
