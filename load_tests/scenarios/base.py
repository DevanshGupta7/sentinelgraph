from locust import HttpUser, between


class BaseSentinelUser(HttpUser):
    """Shared configuration for SentinelGraph workloads."""

    abstract = True

    wait_time = between(0.1, 0.5)

    REQUEST_TIMEOUT = 10

    def get_health(self):
        self.client.get(
            "/health",
            name="GET /health",
            timeout=self.REQUEST_TIMEOUT,
        )

    def post_search(self):
        self.client.post(
            "/api/search",
            json={"query": "test"},
            name="POST /api/search",
            timeout=self.REQUEST_TIMEOUT,
        )

    def post_expensive(self):
        self.client.post(
            "/api/expensive",
            json={"query": "test"},
            name="POST /api/expensive",
            timeout=self.REQUEST_TIMEOUT,
        )
