import asyncio

import httpx

from ai_project_skeleton.config import settings


class APIClient:
    def __init__(
        self,
        base_url: str = settings.api_base_url,
        timeout: float = settings.timeout,
        max_retries: int = settings.max_retries,
        transport: httpx.AsyncBaseTransport | None = None,
        retry_delay: float = 0.5,
    ):
        self.base_url = base_url
        self.timeout = timeout
        self.max_retries = max_retries
        self.transport = transport
        self.retry_delay = retry_delay

    async def get(self, path: str) -> dict:
        async with httpx.AsyncClient(
            base_url=self.base_url,
            timeout=self.timeout,
            transport=self.transport,
        ) as client:
            for attempt in range(self.max_retries + 1):
                try:
                    response = await client.get(path)

                    if response.status_code in (429, 500, 502, 503, 504):
                        response.raise_for_status()

                    response.raise_for_status()
                    return response.json()

                except (httpx.TimeoutException, httpx.TransportError):
                    if attempt == self.max_retries:
                        raise

                except httpx.HTTPStatusError as exc:
                    if (
                        exc.response.status_code not in (429, 500, 502, 503, 504)
                        or attempt == self.max_retries
                    ):
                        raise

                await asyncio.sleep(self.retry_delay * (2**attempt))

        raise RuntimeError("Request failed after all retry attempts")
