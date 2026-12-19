"""Read-only AWS inventory and utilization collection."""
from datetime import datetime, timedelta, timezone

import boto3


def get_session(profile_name=None, region_name=None):
    """Use the standard AWS credential chain; never accept credentials in the UI."""
    return boto3.Session(profile_name=profile_name or None, region_name=region_name or None)


def account_identity(session):
    return session.client("sts").get_caller_identity()


def scan_region(session, region, days=14):
    """Collect running EC2, unattached EBS and CPU metrics; performs no writes."""
    ec2 = session.client("ec2", region_name=region)
    cw = session.client("cloudwatch", region_name=region)
    instances = []
    pager = ec2.get_paginator("describe_instances")
    for page in pager.paginate(Filters=[{"Name": "instance-state-name", "Values": ["running"]}]):
        for reservation in page.get("Reservations", []):
            for instance in reservation.get("Instances", []):
                name = next((tag["Value"] for tag in instance.get("Tags", []) if tag["Key"] == "Name"), "(untagged)")
                end = datetime.now(timezone.utc)
                start = end - timedelta(days=days)
                metrics = cw.get_metric_statistics(
                    Namespace="AWS/EC2", MetricName="CPUUtilization",
                    Dimensions=[{"Name": "InstanceId", "Value": instance["InstanceId"]}],
                    StartTime=start, EndTime=end, Period=86400, Statistics=["Average", "Maximum"],
                ).get("Datapoints", [])
                avg = sum(point["Average"] for point in metrics) / len(metrics) if metrics else None
                peak = max((point["Maximum"] for point in metrics), default=None)
                instances.append({"id": instance["InstanceId"], "name": name,
                                  "type": instance["InstanceType"], "az": instance.get("Placement", {}).get("AvailabilityZone", ""),
                                  "cpu_avg": avg, "cpu_peak": peak, "days": len(metrics)})
    volumes = []
    pager = ec2.get_paginator("describe_volumes")
    for page in pager.paginate(Filters=[{"Name": "status", "Values": ["available"]}]):
        for volume in page.get("Volumes", []):
            volumes.append({"id": volume["VolumeId"], "size": volume["Size"], "type": volume["VolumeType"],
                            "az": volume.get("AvailabilityZone", ""), "created": volume.get("CreateTime")})
    return instances, volumes
