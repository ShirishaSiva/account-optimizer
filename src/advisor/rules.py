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


def aws_recommendations(instances, volumes):
    """Conservative findings from live read-only observations; no price assumptions."""
    findings = []
    for item in instances:
        if item["cpu_avg"] is not None and item["days"] >= 7 and item["cpu_avg"] < 10 and (item["cpu_peak"] or 0) < 40:
            findings.append(Recommendation(
                "Review low-utilization EC2 instance", f'{item["name"]} · {item["id"]} · {item["type"]}', 0,
                "Medium", f'Average CPU {item["cpu_avg"]:.1f}% and peak CPU {item["cpu_peak"]:.1f}% across {item["days"]} daily datapoints. CPU alone does not show memory, disk, or business importance.',
                "Check memory, network, schedules, and owner; then evaluate a smaller instance or schedule-based stop. Savings require current pricing and workload validation."))
    for item in volumes:
        findings.append(Recommendation(
            "Review unattached EBS volume", f'{item["id"]} · {item["size"]} GiB {item["type"]} · {item["az"]}', 0,
            "High", "AWS reports this volume as available (not attached). Confirm snapshot, retention, and recovery requirements before any removal.",
            "Identify the owner and purpose. If obsolete, snapshot if required and remove through your change process. Cost depends on volume type and region."))
    return sorted(findings, key=lambda item: (item.confidence != "High", item.title))
