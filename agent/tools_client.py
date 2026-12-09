"""Resilient async client for Trackaroo mock-tools (connection pooling + 503 retries + idempotency)."""
import asyncio
import os
import random
from typing import Any, Dict, Optional

import httpx


class MockToolsClient:
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = (base_url or os.getenv("MOCK_TOOLS_URL", "http://localhost:8081")).rstrip("/")
        self._client: Optional[httpx.AsyncClient] = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(timeout=10.0)
        return self._client

    async def aclose(self) -> None:
        if self._client is not None and not self._client.is_closed:
            await self._client.aclose()

    async def _request(
        self,
        method: str,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        json_body: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        max_retries: int = 6,
    ) -> httpx.Response:
        url = f"{self.base_url}{path}"
        last_exc: Exception | None = None
        client = await self._get_client()
        for attempt in range(max_retries):
            try:
                resp = await client.request(
                    method, url, params=params, json=json_body, headers=headers
                )
                if resp.status_code == 503 and attempt < max_retries - 1:
                    await asyncio.sleep(0.35 * (2 ** min(attempt, 3)) + random.uniform(0.05, 0.25))
                    continue
                return resp
            except (httpx.TimeoutException, httpx.TransportError) as e:
                last_exc = e
                if attempt < max_retries - 1:
                    await asyncio.sleep(0.35 * (2 ** min(attempt, 3)))
                    continue
                raise
        raise RuntimeError(f"Tool request failed: {last_exc}")

    async def customer_lookup(
        self,
        phone: Optional[str] = None,
        reg_number: Optional[str] = None,
        name: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        if phone:
            resp = await self._request("GET", "/customer_lookup", params={"phone": phone})
            if resp.status_code == 200:
                return resp.json()
        if reg_number:
            resp = await self._request("GET", "/customer_lookup", params={"reg_number": reg_number})
            if resp.status_code == 200:
                return resp.json()
        if name:
            resp = await self._request("GET", "/customer_lookup", params={"name": name})
            if resp.status_code == 200:
                matches = resp.json().get("matches", [])
                if len(matches) == 1:
                    return matches[0]
        return None

    async def slot_availability(self, date: str, window: Optional[str] = None) -> Dict[str, Any]:
        params: Dict[str, str] = {"date": date}
        if window:
            params["window"] = window
        resp = await self._request("GET", "/slot_availability", params=params)
        if resp.status_code == 200:
            return {"ok": True, "data": resp.json()}
        return {"ok": False, "status": resp.status_code, "data": resp.json()}

    async def create_ticket(self, body: Dict[str, Any], idempotency_key: str) -> Dict[str, Any]:
        resp = await self._request(
            "POST",
            "/create_ticket",
            json_body=body,
            headers={"Idempotency-Key": idempotency_key},
            max_retries=7,
        )
        return {"status": resp.status_code, "data": resp.json()}
