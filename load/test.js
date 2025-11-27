import http from 'k6/http';
import { check, sleep } from 'k6';
import execution from 'k6/execution';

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
  // Logging logic (only VU 1 prints)
  if (execution.vu.idInTest === 1) {
    const runTime = new Date() - execution.scenario.startTime;

    // Peak starts after 30s
    if (runTime > 30000 && !peakStarted) {
      console.log(`🚀 Peak load started! (Duration: ${duration})`);
      peakStarted = true;
      lastLogTime = Date.now();
    }

    // Log every 60s during peak
    if (peakStarted && (Date.now() - lastLogTime) >= 60000) {
      console.log(`⏱️  Peak load running for ${Math.floor((Date.now() - lastLogTime) / 1000)}s...`);
      lastLogTime = Date.now();
    }
  }

  // 70% success traffic
  if (Math.random() < 0.7) {
    const res = http.get('http://localhost:8080');
    check(res, {
      'status is 200': (r) => r.status === 200,
    });
  } else {
    // 30% error traffic (500 Internal Server Error)
    const res = http.get('http://localhost:8080/status/500');
    check(res, {
      'status is 500': (r) => r.status === 500,
    });
  }
  sleep(1);
}
