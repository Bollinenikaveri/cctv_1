"""ML analytics service."""

import random
from models.analytics import MLPrediction, FeatureImportance
from ml import (
    data_preprocessing,
    feature_extractor,
    vulnerability_classifier,
    risk_scorer,
    mitigation_recommender,
)


async def predict_dashboard() -> MLPrediction:
    features = [
        FeatureImportance(name="Open Ports", value=0.32),
        FeatureImportance(name="Firmware Age", value=0.28),
        FeatureImportance(name="Failed Auth Attempts", value=0.21),
        FeatureImportance(name="External Exposure", value=0.19),
    ]
    return MLPrediction(
        breach_probability=random.randint(50, 95),
        attack_type=random.choice(
            ["Credential Stuffing", "Brute Force", "Stream Hijacking", "Botnet Join"]
        ),
        impact_score=round(random.uniform(6.5, 9.2), 1),
        future_vulnerability_prediction=random.choice(["Low", "Medium", "High"]),
        feature_importance=features,
    )


async def predict_history(days: int = 14) -> dict:
    """Return a synthetic time series of predicted vulnerability counts and confidence.

    This is a lightweight simulation used for demo/charting purposes.
    """
    from datetime import datetime, timedelta

    # If a MongoDB collection has persisted ml_history, prefer that
    try:
        from core.db import database

        doc = await database.ml_history.find_one({})
        if doc and isinstance(doc, dict) and "items" in doc:
            # remove _id if present
            doc.pop("_id", None)
            return doc
    except Exception:
        # ignore DB errors and fall back to file or generated series
        pass

    now = datetime.utcnow()
    series = []
    # small pool of sample CVEs for demo/sample output
    sample_cves = [
        ("CVE-2023-1234", "Unauthenticated RTSP stream access" , "High"),
        ("CVE-2024-2345", "Buffer overflow in ONVIF service", "Critical"),
        ("CVE-2022-3456", "Default credential acceptance on web UI", "High"),
        ("CVE-2021-4567", "Weak encryption in firmware update", "Medium"),
        ("CVE-2020-5678", "Information disclosure via snapshot endpoint", "Low"),
    ]

    for i in range(days):
        dt = (now - timedelta(days=(days - 1 - i))).isoformat() + "Z"
        # synthetic counts and confidence
        base = random.randint(1, 10)
        trend = int((i / days) * random.randint(0, 5))
        count = base + trend
        confidence = round(random.uniform(0.5, 0.95), 2)

        # attach a few sample vulnerability examples for this day (up to 2)
        samples = []
        sample_count = random.randint(0, min(2, count))
        for _ in range(sample_count):
            cve_id, title, severity = random.choice(sample_cves)
            samples.append(
                {
                    "cve": cve_id,
                    "title": title,
                    "severity": severity,
                    "predicted_date": dt,
                    "likelihood": round(random.uniform(0.45, 0.99), 2),
                }
            )

        series.append(
            {
                "date": dt,
                "predicted_vulnerabilities": count,
                "confidence": confidence,
                "samples": samples,
            }
        )

    # Build a simple future summary for the coming window (last N days of series)
    future_window = series[-7:] if days >= 7 else series
    # flatten samples and pick top unique CVEs by frequency/likelihood
    flat = []
    for s in future_window:
        for ex in s.get("samples", []):
            flat.append(ex)

    # choose up to 5 representative future vulnerabilities
    top_vulns = []
    seen = set()
    # sort by likelihood desc
    flat = sorted(flat, key=lambda x: x.get("likelihood", 0), reverse=True)
    for ex in flat:
        if ex["cve"] in seen:
            continue
        top_vulns.append(ex)
        seen.add(ex["cve"])
        if len(top_vulns) >= 5:
            break

    future_summary = {
        "window_days": len(future_window),
        "predicted_total": sum(p["predicted_vulnerabilities"] for p in future_window),
        "top_vulnerabilities": top_vulns,
    }

    # If a deterministic seed file exists, prefer that for predictable UI/demo
    import json
    from pathlib import Path

    seed_file = Path(__file__).resolve().parents[1] / "data" / "ml_history_seed.json"
    if seed_file.exists():
        try:
            with open(seed_file, "r", encoding="utf-8") as fh:
                data = json.load(fh)
                # basic validation
                if isinstance(data, dict) and "items" in data:
                    return data
        except Exception:
            # fall back to generated series on any error
            pass

    return {"items": series, "future_summary": future_summary}


async def predict_risk(features: dict) -> dict:
    processed = data_preprocessing.preprocess(features)
    scoring = risk_scorer.score(processed)
    return {"risk_score": scoring["risk"], "severity": scoring["tier"], "impact_score": scoring["impact_score"]}


async def predict_attack_type(features: dict) -> dict:
    processed = data_preprocessing.preprocess(features)
    classifier = vulnerability_classifier.classify(processed)
    attack_map = {
        "critical": "Credential Stuffing",
        "high": "Stream Hijacking",
        "medium": "Protocol Downgrade",
        "low": "Reconnaissance",
    }
    attack = attack_map[classifier["label"]]
    return {"predicted_attack": attack, "confidence": round(classifier["probabilities"][classifier["label"]], 2)}


async def recommend_fixes(features: dict) -> dict:
    processed = data_preprocessing.preprocess(features)
    return mitigation_recommender.recommend(processed)


async def full_pipeline_from_scan(scan: dict) -> dict:
    features = feature_extractor.from_scan(scan)
    processed = data_preprocessing.preprocess(features)
    classifier = vulnerability_classifier.classify(processed)
    risk = risk_scorer.score(processed)
    mitigation = mitigation_recommender.recommend(processed)
    return {
        "features": processed,
        "classification": classifier,
        "risk": risk,
        "mitigation": mitigation,
    }

