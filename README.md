# PulseProxy: High-Performance Asynchronous L7 Load Balancer & Reverse Proxy

[![Python Version](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Every modern cloud infrastructure relies heavily on resilient L7 routing layers like Nginx, HAProxy, or Envoy. **PulseProxy** is an enterprise-grade, asynchronous L7 Load Balancer and Reverse Proxy architected entirely in Python using modern concurrency paradigms. 

Built from the ground up to handle high-throughput, non-blocking I/O traffic, PulseProxy sits strategically at the edge of your network—intercepting incoming client traffic, validating it against an aggressive cryptographic security envelope, evaluating load distribution state, and routing it down seamlessly to your underlying application clusters.

---

## 🏗️ Architecture Blueprint

PulseProxy utilizes a completely decoupled, modular runtime architecture designed to minimize request-processing latencies while maximizing background monitoring throughput.

```text
                  [ Public Internet Client Traffic ]
                                 │
                                 ▼
                     ┌───────────────────────┐
                     │ PulseProxy Edge Node  │ (FastAPI / Uvicorn Engine)
                     └───────────┬───────────┘
                                 │
                 ┌───────────────┴───────────────┐
                 ▼                               ▼
       🛡️ [ Rate Limiter ]              🔄 [ Routing Engine ]
     (Token Bucket Algorithm)         (Round-Robin / Least-Conn)
                 │                               │
                 └───────────────┬───────────────┘
                                 │ (Evaluates Cluster State)
                                 ▼
                    ┌─────────────────────────┐
                    │  Background Monitor     │ ◄───┐
                    │ (Async Health Checker)  │     │ (Asynchronous Probes
                    └────────────┬────────────┘     │  Every 5 Seconds)
                                 │                  │
         ┌───────────────────────┼──────────────────┼──────────────────┐
         │                       │                  │                  │
         ▼                       ▼                  ▼                  ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐   ...
│  App Server 01  │     │  App Server 02  │     │  App Server 03  │
│ (Target Backend)│     │ (Target Backend)│     │ (Target Backend)│
└─────────────────┘     └─────────────────┘     └─────────────────┘
