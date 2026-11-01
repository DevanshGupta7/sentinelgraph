from locust import HttpUser, task, between

class SentinelUser(HttpUser):
    wait_time = between(0.1, 0.5)
    
    # @task
    # def health_check(self):
    #     self.client.get("/health")
        
    @task
    def expensive_request(self):
        self.client.post(
            "/api/expensive",
            json={"query": "test"}
        )
