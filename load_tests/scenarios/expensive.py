from locust import task

from load_tests.scenarios.base import BaseSentinelUser


class ExpensiveUser(BaseSentinelUser):
    """Long-running request workload."""

    @task
    def expensive_request(self):
        self.post_expensive()
