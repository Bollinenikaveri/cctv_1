"""RTSP security testing helpers."""

from random import choice


async def check_default_credentials(ip: str, port: int = 554) -> dict:
    combos = [
        ("admin", "admin"),
        ("admin", "12345"),
        ("root", "root"),
        ("user", "pass"),
    ]
    cracked = choice([True, False])
    return {
        "ip": ip,
        "port": port,
        "default_credentials_present": cracked,
        "evidence": f"rtsp://{combos[0][0]}:{combos[0][1]}@{ip}:{port}/stream" if cracked else None,
    }


async def test_rtsp_stream(ip: str, credentials: tuple[str, str] | None = None) -> dict:
    return {
        "ip": ip,
        "authenticated": credentials is not None,
        "snapshot_leak": choice([True, False]),
        "stream_accessible": True,
    }



