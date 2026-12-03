from locust import task

from load_tests.scenarios.base import BaseSentinelUser


class HealthUser(BaseSentinelUser):
    """Lightweight endpoint workload."""

    @task
    def health_check(self):
        self.get_health()
