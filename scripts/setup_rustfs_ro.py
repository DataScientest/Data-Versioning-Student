"""Configure a least-privilege read-only IAM user on RustFS via /rustfs/admin/v3."""

from __future__ import annotations

import argparse
import datetime
import hashlib
import hmac
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


def sigv4_put(
    endpoint: str,
    path_and_query: str,
    body: bytes,
    access_key: str,
    secret_key: str,
) -> tuple[int, str]:
    """Send an AWS SigV4 signed PUT request to the RustFS admin API."""
    now = datetime.datetime.now(datetime.timezone.utc)
    amz_date = now.strftime("%Y%m%dT%H%M%SZ")
    date_stamp = now.strftime("%Y%m%d")
    region, service = "us-east-1", "s3"

    parsed = urllib.parse.urlsplit(endpoint + path_and_query)
    host = parsed.netloc
    canonical_uri = parsed.path or "/"
    params = urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
    params.sort()
    canonical_qs = "&".join(
        f"{urllib.parse.quote(k, safe='-_.~')}={urllib.parse.quote(v, safe='-_.~')}"
        for k, v in params
    )

    payload_hash = hashlib.sha256(body).hexdigest()
    canonical_headers = (
        f"host:{host}\n"
        f"x-amz-content-sha256:{payload_hash}\n"
        f"x-amz-date:{amz_date}\n"
    )
    signed_headers = "host;x-amz-content-sha256;x-amz-date"
    canonical_request = (
        f"PUT\n{canonical_uri}\n{canonical_qs}\n{canonical_headers}\n{signed_headers}\n{payload_hash}"
    )

    scope = f"{date_stamp}/{region}/{service}/aws4_request"
    str_to_sign = (
        f"AWS4-HMAC-SHA256\n{amz_date}\n{scope}\n"
        f"{hashlib.sha256(canonical_request.encode()).hexdigest()}"
    )

    def sign(key: bytes, msg: str) -> bytes:
        return hmac.new(key, msg.encode(), hashlib.sha256).digest()

    k_date = sign(("AWS4" + secret_key).encode(), date_stamp)
    k_region = hmac.new(k_date, region.encode(), hashlib.sha256).digest()
    k_service = hmac.new(k_region, service.encode(), hashlib.sha256).digest()
    k_signing = hmac.new(k_service, b"aws4_request", hashlib.sha256).digest()
    signature = hmac.new(k_signing, str_to_sign.encode(), hashlib.sha256).hexdigest()

    headers = {
        "Host": host,
        "x-amz-date": amz_date,
        "x-amz-content-sha256": payload_hash,
        "Authorization": (
            f"AWS4-HMAC-SHA256 Credential={access_key}/{scope}, "
            f"SignedHeaders={signed_headers}, Signature={signature}"
        ),
    }
    if body:
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(
        endpoint + path_and_query,
        data=body if body else None,
        headers=headers,
        method="PUT",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, resp.read().decode()
    except urllib.error.HTTPError as err:
        return err.code, err.read().decode()


def main() -> None:
    parser = argparse.ArgumentParser(description="Create read-only CI policy and user on RustFS.")
    parser.add_argument("--endpoint", default=os.environ.get("RUSTFS_ENDPOINT", "http://rustfs:9000"))
    parser.add_argument("--admin-key", default=os.environ.get("AWS_ACCESS_KEY_ID", "rustfsadmin"))
    parser.add_argument("--admin-secret", default=os.environ.get("AWS_SECRET_ACCESS_KEY", "rustfsadmin"))
    parser.add_argument("--policy-name", default="silice-ro")
    parser.add_argument("--policy-file", type=Path, default=Path("policies/silice-ci-ro.json"))
    parser.add_argument("--user-key", default="silice-ci-ro")
    parser.add_argument("--user-secret", default="silice-ci-ro-secret")
    args = parser.parse_args()

    policy_bytes = args.policy_file.read_bytes()
    steps = [
        ("add-canned-policy", f"/rustfs/admin/v3/add-canned-policy?name={args.policy_name}", policy_bytes),
        (
            "add-user",
            f"/rustfs/admin/v3/add-user?accessKey={args.user_key}",
            json.dumps({"secretKey": args.user_secret, "status": "enabled"}).encode(),
        ),
        (
            "set-user-or-group-policy",
            f"/rustfs/admin/v3/set-user-or-group-policy?policyName={args.policy_name}&userOrGroup={args.user_key}&isGroup=false",
            b"",
        ),
    ]

    for label, path, payload in steps:
        status, text = sigv4_put(args.endpoint, path, payload, args.admin_key, args.admin_secret)
        if status not in (200, 204):
            raise RuntimeError(f"Step {label} failed ({status}): {text}")
        print(f"{label}: HTTP {status}")

    print(f"Read-only user '{args.user_key}' configured with policy '{args.policy_name}'.")


if __name__ == "__main__":
    main()
