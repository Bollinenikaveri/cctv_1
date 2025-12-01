"""Helper functions for checking notification preferences."""

from api.settings import _notification_settings


def should_send_login_alerts() -> bool:
    """Check if login alerts are enabled in settings."""
    return _notification_settings.get("send_login_alerts", True)


def should_send_vulnerability_alerts() -> bool:
    """Check if vulnerability alerts are enabled in settings."""
    return _notification_settings.get("send_vulnerability_alerts", True)


def should_send_scan_reports() -> bool:
    """Check if scan reports are enabled in settings."""
    return _notification_settings.get("send_scan_reports", True)


def get_notification_email() -> str:
    """Get the configured notification email address."""
    return _notification_settings.get("notification_email", "soc@sih-team.gov")
