import http from 'k6/http';
import { check, sleep } from 'k6';
import execution from 'k6/execution';

// Configuration
const duration = __ENV.DURATION || '2m';
const target = parseInt(__ENV.TARGET) || 100;

export const options = {
  stages: [
    { duration: '30s', target: target }, // Ramp up to target users
    { duration: duration, target: target },  // Stay at target users for specified duration
    { duration: '30s', target: 0 },  // Ramp down
  ],
  thresholds: {
    http_req_duration: ['p(95)<500'], // 95% of requests should be below 500ms
  },
};

let lastLogTime = 0;
let peakStarted = false;

export default function () {
  // Scenario 1: Frontend (Healthy) - Port 80 (via Ingress)
  // 100% Success
  const resFrontend = http.get('http://localhost');
  check(resFrontend, {
    'Frontend 200': (r) => r.status === 200,
  });

  // Scenario 2: Backend (Unhealthy) - Port 80/backend (via Ingress)
  // 50% Success, 50% Error
  // This simulates a flaky service or one under attack/chaos
  if (Math.random() < 0.5) {
    const resBackend = http.get('http://localhost/backend');
    check(resBackend, {
      'Backend 200': (r) => r.status === 200,
    });
  } else {
    const resBackend = http.get('http://localhost/backend/status/500');
    check(resBackend, {
      'Backend 500': (r) => r.status === 500,
    });
  }
  
  sleep(1);
}
