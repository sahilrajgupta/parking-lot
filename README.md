# Parking Lot System Design

A production-grade parking lot system built to learn and demonstrate system design concepts — clean architecture, domain-driven design, CQRS, and event-driven patterns.

## Features

- Core parking operations (entry / exit / payment)
- Multiple vehicle types (motorcycle, car, truck)
- Reservations / advance booking
- Real-time display boards (available spots per floor / type)
- Admin dashboard (monitoring, analytics, pricing control)
- Single parking lot location

---

## Architecture

Built on **Hexagonal (Clean) Architecture** with **DDD** and **CQRS**.

```
src/
├── domain/              ← Pure business logic. No frameworks, no DB, no HTTP
│   ├── entities/        ← Vehicle, ParkingSpot, Ticket, Reservation, Payment
│   ├── value_objects/   ← VehicleType, SpotType, Money (immutable, no identity)
│   ├── repositories/    ← Interfaces only (ports) — DB-agnostic contracts
│   ├── services/        ← SpotAllocationService, PricingService, AvailabilityService
│   └── events/          ← VehicleEntered, VehicleExited, PaymentProcessed
│
├── application/         ← Orchestrates use cases. Thin layer, no business logic
│   ├── commands/        ← CQRS write side: EnterVehicle, ExitVehicle, MakeReservation
│   ├── queries/         ← CQRS read side: GetAvailability, GetTicket, GetAnalytics
│   └── handlers/        ← Wires commands/events to domain services
│
├── infrastructure/      ← Concrete implementations of domain ports (adapters)
│   ├── persistence/     ← SQLAlchemy models, repo implementations, migrations
│   ├── cache/           ← Redis — real-time spot availability, display boards
│   ├── messaging/       ← Event bus (pub/sub for domain events)
│   ├── payment/         ← Payment gateway adapter (Stripe etc.)
│   └── display/         ← Display board publisher (WebSocket/SSE)
│
├── interfaces/          ← Entry points into the system
│   ├── api/             ← REST API — parking operations
│   ├── admin/           ← Admin dashboard API — analytics, pricing control
│   └── events/          ← Async event consumers
│
└── shared/              ← Cross-cutting: config, logger, exceptions
```

---

## Key Design Patterns

| Pattern | Where | Why |
|---|---|---|
| **Hexagonal / Clean Arch** | All layers | Domain has zero external deps — fully testable |
| **DDD** | `domain/` | Entities, value objects, domain events, ubiquitous language |
| **Repository** | `domain/repositories/` → `infrastructure/persistence/` | Swap DB without touching business logic |
| **CQRS** | `application/commands/` vs `queries/` | Reads (availability, display) scale differently than writes |
| **Domain Events** | `domain/events/` + `infrastructure/messaging/` | Decouples entry → payment → display board updates |
| **Strategy** | `domain/services/PricingService` | Plug in different pricing rules (peak, type-based) |
| **Observer** | Event bus | Display boards react to spot changes without polling |
