# TSQR.Common/Messaging

Date: 2027-01-01

Describes `TSQR.Common` 1.10.0 and `TSQR.Common.Messaging.RabbitMq`.

Status: the integration-event contracts, stable event names and versions, the
outbox pipeline, the RabbitMQ transport, the consumer and the inbox contracts
are implemented. Four services wire them: `tsqr-tool-lib`, `tsqr-autheo`,
`tsqr-identity` and `tsqr-communities`. The service outbox tables do not store
every envelope field (see [Envelope fields](#envelope-fields)).

## 1. What this package is

`TSQR.Common/Messaging` is a set of **ports** for integration events plus two
implementations of the cross-service path:

- the publish side, an outbox-backed event bus (`OutboxCrossDomainEventBus`)
- the delivery side, in the separate package `TSQR.Common.Messaging.RabbitMq`:
  a publisher transport and a consumer that uses an inbox

The core package does not know about a broker or a database. Those concerns
belong to the service that hosts the outbox:

- the **store** is a `DapperOutboxStore` in each publishing service
- the **background publisher** is an `OutboxPublisherService` in each publishing
  service
- the **transport** is `RabbitMqIntegrationEventTransport`, registered by
  `AddTsqrRabbitMqTransport`
- the **consumer** is `IntegrationEventProcessor`, registered by
  `AddTsqrIntegrationEventConsumer`, with one `DapperInboxStore` per consuming
  service

This separation is the point: the shared package defines the contract, and each
service chooses how to persist its outbox and inbox.

## 2. Class map

| Type | Kind | Responsibility |
|---|---|---|
| `IIntegrationEvent` | interface | Marker for an event that crosses a service/bounded-context boundary. Carries `EventId`, `OccurredOn`, `EventVersion` (default 1), `CommunityId` (default null) and `CorrelationId` (default null). |
| `IntegrationEvent` | abstract record | Convenience base class. Sets `EventId` and `OccurredOn` at construction and has init properties for `EventVersion`, `CommunityId` and `CorrelationId`. |
| `IntegrationEventNameAttribute` | attribute | Class-only, not inherited. Gives an event its stable wire name. |
| `IntegrationEventNames` | static class | `For(Type)` and `For<TEvent>()` return the stable name of an event type. |
| `ICrossDomainEventBus` | interface | Publishes an integration event. The caller does not know whether the event goes to an outbox, broker, or HTTP endpoint. |
| `IIntegrationEventHandler<TEvent>` | interface | Consumer-side contract for handling a received integration event. |
| `OutboxMessage` | record | Persisted envelope: event id, stable event name, JSON payload, occurrence time, attempts, last error, event version, community id and correlation id. |
| `IOutboxStore` | interface | Durable store for outbox messages: enqueue, dequeue a batch, mark processed, mark failed. |
| `OutboxCrossDomainEventBus` | sealed class | `ICrossDomainEventBus` implementation. Serializes the event to JSON and writes an `OutboxMessage`; it does **not** deliver it. |
| `IIntegrationEventTransport` | interface | Adapter used by the outbox publisher to send an `OutboxMessage` to a broker, HTTP endpoint or other transport. |
| `IInboxStore` | interface | Consumer-side idempotency store. `TryBeginAsync(eventId, consumer)` records the event and returns `false` when that consumer already processed it. |
| `IInboxUnitOfWork` | interface | Transaction that spans the inbox row and the writes of the event handlers: begin, commit, roll back. |

The RabbitMQ package (`TSQR.Common.Messaging.RabbitMq`) adds:

| Type | Kind | Responsibility |
|---|---|---|
| `RabbitMqIntegrationEventTransport` | sealed class | `IIntegrationEventTransport` implementation. Publishes to the exchange `tsqr.integration-events` and requires a broker confirm. Throws `IntegrationEventPublishException` when the broker does not confirm. |
| `AddTsqrRabbitMqTransport` | extension | Registers the transport from the `RabbitMq` configuration section (`RabbitMqOptions`). |
| `AddTsqrIntegrationEventConsumer` | extension | Registers the consumer from the `RabbitMq:Consumer` section (`IntegrationEventConsumerOptions`). |
| `AddIntegrationEventHandler<TEvent, THandler>` | extension | Maps the stable name of `TEvent` to the event type and registers `THandler` as an `IIntegrationEventHandler<TEvent>`. |
| `IntegrationEventHandlerRegistry` | class | Maps each stable name to one event type. |
| `IntegrationEventProcessor` | class | Handles one received message: reads it, begins the inbox transaction, calls the handlers, commits, and returns the ack, retry or dead-letter outcome. |
| `RabbitMqOptions` | options | `Host`, `Port`, `User`, `Password`, `VirtualHost`, `DeclareTopology` (default true). |
| `IntegrationEventConsumerOptions` | options | `ServiceName`, `DeliveryLimit` (default 5), `PrefetchCount` (default 10). |
| `RabbitMqTopologyMissingException` | exception | Thrown at start when `DeclareTopology` is false and a required exchange or queue does not exist. |

The concrete runtime classes for each service live in that service:

| Type | Location | Responsibility |
|---|---|---|
| `DapperOutboxStore` | each publishing service, Infrastructure | PostgreSQL implementation of `IOutboxStore`, using the command's unit of work and the `OutboxMessages` table. |
| `OutboxPublisherService` | each publishing service, WebApi | Background `IHostedService`. In tool-lib it polls every 5 seconds, publishes up to 50 rows, and marks them processed or failed. |
| `DapperInboxStore` and `SqlInboxUnitOfWork` | each consuming service, Infrastructure | PostgreSQL implementations of `IInboxStore` and `IInboxUnitOfWork`. tool-lib writes to `processed_integration_events`. |
| `ResilientIntegrationEventConsumer` | tool-lib, WebApi | Hosted service that starts the RabbitMQ consumer and retries the start every 5 seconds when it fails. |

### Stable event names and versions

Each integration event has a wire name that does not depend on its CLR type.

- Declare the name with `[IntegrationEventName("...")]` on the event class. The
  attribute is not inherited, so each concrete event declares its own name.
- `IntegrationEventNames.For(type)` returns the attribute's name. An event
  without the attribute falls back to `Type.FullName`, and then to `Type.Name`.
  The result is cached.
- The stable name is `OutboxMessage.EventType`. The RabbitMQ transport uses it as
  the routing key and as the AMQP `type`. The consumer looks up the event type
  by this name.
- The code does not enforce a name format. The services use plain names such as
  `UserRegistered`, `AccountConfirmed` and `MemberJoinedCommunity`, and dotted
  names for the tool-lib reminders, `tool-library.pickup-due-reminder` and
  `tool-library.return-reminder`. Pick one convention for new events and keep it.
- An event without the attribute uses its CLR full name on the wire. Renaming or
  moving the class then changes the contract. Every event that crosses a service
  boundary should carry the attribute.
- Two event types must not share a name. `AddIntegrationEventHandler` throws
  `InvalidOperationException` when a name is already mapped to a different type.

`IIntegrationEvent.EventVersion` is 1 by default, and `IntegrationEvent` has the
same default. The version is carried in `OutboxMessage.EventVersion`, in the
payload, and in the `event-version` AMQP header. The name carries no version
suffix, and the consumer does not check `EventVersion`: it deserializes the
payload into the registered type. Give an event a new name when a change breaks
existing consumers.

### Envelope fields

- `OutboxCrossDomainEventBus` fills `EventVersion`, `CommunityId` and
  `CorrelationId` from the event. The payload is the event serialized with
  `JsonSerializerDefaults.Web`. For an event derived from `IntegrationEvent`, the
  payload also contains `eventVersion`, `communityId` and `correlationId`.
- `RabbitMqIntegrationEventTransport` sends `EventVersion` as the `event-version`
  header, `CommunityId` as the `community_id` header when it is set, and
  `CorrelationId` as the AMQP correlation id. `EventId` is the AMQP `message_id`.
- The service outbox tables store `EventId`, `EventType`, `Payload` and
  `OccurredOn` (tool-lib and communities), and also `Attempts` and `LastError`
  (autheo and identity). No service table stores `EventVersion`, `CommunityId`
  or `CorrelationId`.
- The publishers read rows back with only the stored columns. In the current
  services the transport therefore sends `event-version` as 1, and it sends no
  `community_id` and no correlation id. The community and correlation values are
  in the payload JSON only.

## 3. Class diagram

```mermaid
classDiagram
    direction LR

    class IIntegrationEvent {
        <<interface>>
        +Guid EventId
        +DateTime OccurredOn
        +int EventVersion
        +Nullable~int~ CommunityId
        +string CorrelationId
    }

    class IntegrationEvent {
        <<abstract>>
        +Guid EventId
        +DateTime OccurredOn
        +int EventVersion
        +Nullable~int~ CommunityId
        +string CorrelationId
    }

    class IntegrationEventNameAttribute {
        <<attribute>>
        +string Name
    }

    class IntegrationEventNames {
        <<static>>
        +For(Type eventType) string
    }

    class ICrossDomainEventBus {
        <<interface>>
        +PublishAsync(TEvent integrationEvent, CancellationToken cancellationToken) Task
    }

    class IIntegrationEventHandler~TEvent~ {
        <<interface>>
        +HandleAsync(TEvent integrationEvent, CancellationToken cancellationToken) Task
    }

    class OutboxMessage {
        <<record>>
        +Guid EventId
        +string EventType
        +string Payload
        +DateTime OccurredOn
        +int Attempts
        +string LastError
        +int EventVersion
        +Nullable~int~ CommunityId
        +string CorrelationId
    }

    class IOutboxStore {
        <<interface>>
        +EnqueueAsync(OutboxMessage message, CancellationToken cancellationToken) Task
        +DequeueAsync(int batchSize, CancellationToken cancellationToken) Task
        +MarkProcessedAsync(Guid eventId, CancellationToken cancellationToken) Task
        +MarkFailedAsync(Guid eventId, string error, CancellationToken cancellationToken) Task
    }

    class IIntegrationEventTransport {
        <<interface>>
        +PublishAsync(OutboxMessage message, CancellationToken cancellationToken) Task
    }

    class RabbitMqIntegrationEventTransport {
        <<sealed>>
        +PublishAsync(OutboxMessage message, CancellationToken cancellationToken) Task
    }

    class OutboxCrossDomainEventBus {
        <<sealed>>
        +PublishAsync(TEvent integrationEvent, CancellationToken cancellationToken) Task
    }

    class IInboxStore {
        <<interface>>
        +TryBeginAsync(Guid eventId, string consumer, CancellationToken cancellationToken) Task~bool~
    }

    class IInboxUnitOfWork {
        <<interface>>
        +BeginAsync(CancellationToken cancellationToken) Task
        +CommitAsync(CancellationToken cancellationToken) Task
        +RollbackAsync(CancellationToken cancellationToken) Task
    }

    class IntegrationEventProcessor {
        <<sealed>>
        +ProcessAsync(IncomingIntegrationEvent message, CancellationToken cancellationToken) Task~IntegrationEventConsumeOutcome~
    }

    IIntegrationEvent <|.. IntegrationEvent
    IntegrationEventNames ..> IntegrationEventNameAttribute : reads
    IntegrationEventNames ..> IIntegrationEvent : names
    ICrossDomainEventBus <|.. OutboxCrossDomainEventBus
    OutboxCrossDomainEventBus --> IOutboxStore : enqueue
    OutboxCrossDomainEventBus ..> IntegrationEventNames : stable name
    OutboxCrossDomainEventBus ..> OutboxMessage : creates
    IOutboxStore ..> OutboxMessage : persists
    IIntegrationEventTransport <|.. RabbitMqIntegrationEventTransport
    IIntegrationEventTransport ..> OutboxMessage : delivers
    IntegrationEventProcessor --> IInboxStore : TryBeginAsync
    IntegrationEventProcessor --> IInboxUnitOfWork : transaction
    IntegrationEventProcessor ..> IIntegrationEventHandler~TEvent~ : invokes
```

## 4. Architectural view

The important detail is that two different event systems exist side by side:

1. **Domain events** (`TSQR.Common.Events`) are in-process. They are dispatched
   by `DomainEventOrchestrator` before the database transaction commits, so an
   in-transaction handler can participate in the same transaction.
2. **Integration events** (`TSQR.Common.Messaging`) are cross-service. They are
   written to the outbox in the command transaction and delivered later by a
   background publisher. A consuming service receives them through the RabbitMQ
   consumer and records each one in its inbox.

```mermaid
flowchart TB
    subgraph Common["TSQR.Common (shared NuGet package)"]
        C_BUS["ICrossDomainEventBus"]
        C_OUTBOX["OutboxCrossDomainEventBus"]
        C_STORE["IOutboxStore"]
        C_TRANSPORT["IIntegrationEventTransport"]
        C_EVENT["IIntegrationEvent / IntegrationEvent"]
        C_HANDLER["IIntegrationEventHandler&lt;TEvent&gt;"]
        C_INBOX["IInboxStore / IInboxUnitOfWork"]
    end

    subgraph RmqPkg["TSQR.Common.Messaging.RabbitMq (shared NuGet package)"]
        R_TRANSPORT["RabbitMqIntegrationEventTransport"]
        R_PROC["IntegrationEventProcessor"]
    end

    subgraph ToolLib["tsqr-tool-lib process"]
        API["API / command handler"]
        ORCH["DomainEventOrchestrator"]
        AGG["Aggregate"]
        REPO["Repository"]
        PROD["In-transaction domain-event handler<br/>(producer)"]
        STORE["DapperOutboxStore"]
        PUB["OutboxPublisherService"]
        CONS["Consumer handlers"]
    end

    DB[("PostgreSQL<br/>aggregate tables, OutboxMessages,<br/>inbox table")]
    BROKER["RabbitMQ exchange<br/>tsqr.integration-events"]
    QUEUE["Consumer queue<br/>S.integration-events"]

    API --> AGG
    AGG --> REPO
    REPO -->|"same transaction"| DB
    API --> ORCH
    ORCH -->|"dispatch domain events<br/>before commit"| AGG
    ORCH -->|"commit aggregate + outbox<br/>in one transaction"| DB
    ORCH -->|"dispatch in-transaction handler"| PROD
    PROD -->|"PublishAsync"| C_BUS
    C_BUS -.->|"implemented by"| C_OUTBOX
    C_OUTBOX -->|"EnqueueAsync"| C_STORE
    C_STORE -.->|"implemented by"| STORE
    STORE -->|"INSERT ... ON CONFLICT"| DB
    PUB -->|"DequeueAsync / Mark*"| STORE
    PUB -->|"PublishAsync(message)"| C_TRANSPORT
    C_TRANSPORT -.->|"implemented by"| R_TRANSPORT
    R_TRANSPORT -->|"publish, broker confirm"| BROKER
    BROKER -->|"routing key = event name"| QUEUE
    QUEUE --> R_PROC
    R_PROC -->|"TryBeginAsync, handlers, commit, then ack"| C_INBOX
    R_PROC -->|"invoke"| CONS
    CONS -.->|"implements"| C_HANDLER
    C_EVENT -.->|"payload contract"| C_OUTBOX
```

## 5. Sequence diagram

The producer leg writes the outbox in the command transaction. The delivery leg
publishes through the RabbitMQ transport and is acknowledged by the consumer
after its inbox transaction commits.

```mermaid
sequenceDiagram
    autonumber
    participant API as API / command handler
    participant ORCH as DomainEventOrchestrator
    participant AGG as Aggregate
    participant PROD as Producer handler
    participant BUS as OutboxCrossDomainEventBus
    participant STORE as DapperOutboxStore
    participant DB as PostgreSQL
    participant PUB as OutboxPublisherService
    participant TR as RabbitMqIntegrationEventTransport
    participant BRK as RabbitMQ
    participant SVC as IntegrationEventProcessor

    rect rgb(235, 245, 255)
    Note over API,DB: Phase 1 - command transaction (atomic)
    API->>AGG: Execute domain operation
    AGG-->>API: Mutated aggregate + domain events
    API->>ORCH: SaveEntitiesAsync(aggregate)
    ORCH->>AGG: Read DomainEvents
    ORCH->>PROD: Dispatch in-transaction domain handler
    PROD->>BUS: PublishAsync(integrationEvent)
    BUS->>BUS: Serialize with JsonSerializerDefaults.Web
    BUS->>STORE: EnqueueAsync(OutboxMessage)
    STORE->>DB: INSERT ... ON CONFLICT DO NOTHING
    ORCH->>DB: COMMIT aggregate + outbox row
    Note over ORCH,DB: Both commit or both roll back
    ORCH-->>API: Success
    end

    rect rgb(235, 255, 235)
    Note over PUB,SVC: Phase 2 - background delivery (at-least-once)
    loop Every 5 seconds in tool-lib, batch of 50
        PUB->>STORE: DequeueAsync(50)
        STORE->>DB: SELECT unprocessed and due rows
        DB-->>STORE: OutboxMessage list
        PUB->>TR: PublishAsync(message)
        TR->>BRK: Publish (message_id = EventId, type = EventName)
        BRK-->>TR: Confirm
        BRK->>SVC: Deliver from S.integration-events
        SVC->>DB: Inbox TryBeginAsync(EventId, ServiceName) in a transaction
        alt Not yet processed and handlers succeed
            SVC->>DB: Handler writes and COMMIT
            SVC->>BRK: Ack
        else Already in the inbox
            SVC->>BRK: Ack, no handler call
        else Handler or commit fails
            SVC->>DB: ROLLBACK
            SVC->>BRK: Reject with requeue, up to DeliveryLimit then DLQ
        end
        alt Delivery succeeds
            TR-->>PUB: Ack
            PUB->>STORE: MarkProcessedAsync(EventId)
            STORE->>DB: UPDATE ProcessedOn
        else Delivery throws
            PUB->>STORE: MarkFailedAsync(EventId, error)
            STORE->>DB: UPDATE Attempts and NextAttemptOn
        end
        PUB->>DB: COMMIT batch markers
    end
    end
```

### Step-by-step

1. A command handler mutates an aggregate and calls
   `DomainEventOrchestrator.SaveEntitiesAsync`.
2. The orchestrator dispatches the aggregate's in-transaction domain events.
3. An in-transaction handler (the producer) calls
   `ICrossDomainEventBus.PublishAsync`.
4. `OutboxCrossDomainEventBus` serializes the event with
   `JsonSerializerDefaults.Web` and creates an `OutboxMessage`. `EventType` is
   the stable name from `IntegrationEventNames.For`; `Payload` is JSON.
5. `DapperOutboxStore.EnqueueAsync` inserts the row through the same
   `ISqlUnitOfWork`/transaction as the aggregate writes. The insert uses
   `ON CONFLICT (EventId) DO NOTHING`, so re-enqueuing the same event is safe.
6. The orchestrator commits. The aggregate change and the outbox row are now
   durable together; if the command rolls back, neither exists.
7. In tool-lib, `OutboxPublisherService` wakes up every 5 seconds, takes up to
   50 rows whose `ProcessedOn` is null and whose `NextAttemptOn` is due, and
   publishes them sequentially.
8. On success, `MarkProcessedAsync` sets `ProcessedOn`. On failure,
   `MarkFailedAsync` increments `Attempts`, records `LastError`, and schedules
   the next attempt with `LEAST(Attempts + 1, 10) * 30 seconds` (30 seconds up
   to 5 minutes).
9. The RabbitMQ transport publishes the message to `tsqr.integration-events` and
   waits for the broker confirm. The routing key and the AMQP `type` are the
   stable name, and the AMQP `message_id` is the `EventId`.
10. The consuming service's `IntegrationEventProcessor` begins a transaction,
    calls `IInboxStore.TryBeginAsync(EventId, ServiceName)`, calls the handlers
    registered for the name, commits, and then acks. A message that the inbox
    already holds is acked without calling a handler.

Delivery is **at-least-once**, not exactly-once. A duplicate can occur if the
transport succeeds but the `ProcessedOn` update or its commit fails afterward.
The consumer's inbox makes the redelivery a no-op, which is why `EventId` is
part of the contract.

## 6. Problems these classes solve in TSQR

TSQR is split across separate services (`tsqr-autheo`, `tsqr-identity`,
`tsqr-communities`, `tsqr-support`, `tsqr-soup-kitchen`, `tsqr-tool-lib`,
`tsqr-gateway`, and the UIs). A tool-library operation often has consequences
outside the tool-library database: a loan becomes overdue, a reservation
becomes available, a member is verified, a tool is registered. Calling another
service directly from a command handler creates the classic dual-write problem.

| Problem | How the messaging classes address it | Why it matters for TSQR |
|---|---|---|
| **Dual write / lost events** | Aggregate write and `OutboxMessages` insert share one local transaction. The publisher runs later. | The loan/return/reservation state and the notification event cannot diverge because one side committed. |
| **Ghost events** | The outbox row is rolled back with the command if the aggregate write fails. | A failed loan cannot still produce a "loan created" notification. |
| **Temporary transport failure** | `MarkFailedAsync` records the error and schedules a retry; the event stays durable. | A notification service or broker being down does not lose the business event. |
| **Service coupling** | Producers depend on `ICrossDomainEventBus`; consumers depend on `IIntegrationEventHandler<T>`. Neither side knows the other's URL or implementation. | Tool-lib can publish without taking a runtime dependency on support/identity/communities. |
| **Transport changes** | `IIntegrationEventTransport` isolates the delivery mechanism. The RabbitMQ transport is one implementation. | Another transport can replace it without changing command handlers. |
| **Duplicate delivery** | `EventId` is the AMQP `message_id` and the inbox key. The consumer records each event in the same transaction as the handler writes. | A redelivery after a timeout or crash is acked without a second side effect. |
| **Auditability / replay** | The full JSON payload, type, occurrence time, attempts, and last error are persisted in the publishing service's `OutboxMessages` table. | An operator can inspect what was produced and why delivery failed; a replay tool can be added later. |
| **Testability** | `IOutboxStore`, `IInboxStore` and `IIntegrationEventTransport` are small interfaces. | The outbox bus can be unit-tested without a database or broker (there is already such a test). |

### When to use which event type

| Need | Use |
|---|---|
| Same service, same transaction, must roll back together | `IDomainEventHandler<TEvent>` and `DomainEventOrchestrator` |
| Slow side effect after commit, best effort, no rollback | `IPostCommitDomainEventHandler<TEvent>` |
| Cross-service durable handoff, eventual consistency | `IIntegrationEvent` through the outbox |

The outbox is for side effects and cross-service workflows, not for decisions
that need an immediate, strongly consistent answer. A command that must know
"is this item available right now?" should keep that check local or use a
synchronous query; it should not wait for an integration event round trip.

**Usage rule:** for the outbox guarantee, call
`ICrossDomainEventBus.PublishAsync` while the command's unit-of-work transaction
is still open — normally from an in-transaction domain-event handler. A
post-commit handler runs after the commit; enqueueing there is not atomic with
the aggregate write and should only be used for best-effort work.

### Created events

Raise a created integration event only after the aggregate has its database id.

- Why: a domain event raised in the aggregate's factory, before the row is
  inserted, can carry an id that is not assigned yet. `ReservationCreatedDomainEvent`
  is raised from `Reservation.Create` in tool-lib, and the audit finding D-8 in
  `tsqr-domain/thegoodandthebad-v3.5.md` records `ReservationCreated.ReservationId = 0`.
  A consumer then receives a reference that points to nothing.
- How to comply, either:
  - publish from an in-transaction handler that runs after the repository has
    assigned the id, and put the id in the payload at that point; or
  - use an id that the client or the aggregate generates at construction (for
    example a `Guid`), so the id exists before the insert.
- Do not put a zero or default id in a payload.

This rule applies to new and changed events. It is not a claim that the existing
events already follow it.

## 7. Current state in the TSQR stack

- `tsqr-tool-lib`, `tsqr-autheo`, `tsqr-identity` and `tsqr-communities` each
  register `IOutboxStore` (`DapperOutboxStore`) and `ICrossDomainEventBus`
  (`OutboxCrossDomainEventBus`), and each runs an `OutboxPublisherService`.
- In all four services the RabbitMQ transport is registered only when
  `RabbitMq:Host` is set. Without that setting no transport is registered. In
  `tsqr-tool-lib` the publisher runs regardless; in the other three services it is
  registered in the same `RabbitMq:Host` block. The consumer is registered the
  same way in `tsqr-tool-lib`, `tsqr-autheo` and `tsqr-identity` only.
  `tsqr-communities` registers no consumer and no inbox store.
- The transport is registered by `AddTsqrRabbitMqTransport`. The consumer is registered with `AddTsqrIntegrationEventConsumer` and
  `AddIntegrationEventHandler<TEvent, THandler>` in:
  - `tsqr-tool-lib`: `UserRegistered`, `UserNameChanged`.
  - `tsqr-autheo`: `UserRegistered`, `UserNameChanged`, `UserEmailChanged`,
    `MemberJoinedCommunity`, `MemberLeftCommunity`.
  - `tsqr-identity`: `AccountConfirmed`, `UserEmailChangeRejected`.
  - `tsqr-communities` publishes `MemberJoinedCommunity` and
    `MemberLeftCommunity` and does not consume any event.
- `tsqr-tool-lib` publishes `tool-library.pickup-due-reminder` and
  `tool-library.return-reminder` from in-transaction domain-event handlers
  (`PickupDueReminderOutboxHandler`, `ReturnReminderOutboxHandler`) and sets
  `CommunityId` on them.
- Each service keeps its own copy of the event records it sends or receives.
  `UserRegistered` exists in autheo, identity and tool-lib, for example. The
  name and the payload shape must agree by convention.
- The domain-event pipeline is active and separate; it handles in-process
  aggregate side effects such as inventory reservations and queue promotion.

## 8. Design notes and current limitations

- **At-least-once, not exactly-once.** The RabbitMQ consumer deduplicates by
  `EventId` through its inbox. Any other consumer must deduplicate itself.
- **No strict ordering.** Messages are selected by `OccurredOn`, but a retry
  delays one message while later messages can proceed. Do not rely on global or
  per-aggregate ordering.
- **No dead-letter in the outbox.** After `Attempts` reaches 10, the retry
  interval stays at 5 minutes and the message is retried indefinitely. A poison
  message needs operational handling. The broker dead-letter queue applies only
  to consumers (see below).
- **Consumer dead-letter.** A message with an invalid `message_id`, an unregistered
  event name or an unreadable body goes to the dead-letter queue
  (`S.integration-events.dlq`) at once. A handler or commit failure is rejected
  with requeue and redelivered up to `DeliveryLimit` times, then dead-lettered.
  Changing `DeliveryLimit` on an existing queue requires recreating the queue.
- **Inbox and outbox grow.** No code in the current services deletes the
  `OutboxMessages` rows or the inbox rows. A retention job is still needed.
- **No claim or lock on outbox rows.** The dequeue queries in tool-lib and autheo
  take no row lock, so two publisher instances can send the same message.
  Consumers deduplicate by `EventId`.
- **Markers commit once per batch.** The publisher marks each row processed or
  failed right after its transport call, but commits all markers once at the end
  of the batch. A slow broker call therefore holds that transaction open, and a
  crash before the commit resends every message published in the batch. Consumers
  absorb the resends through the inbox.
- **Envelope fields are not stored.** `EventVersion`, `CommunityId` and
  `CorrelationId` are not in the service outbox tables, so the transport sends
  `event-version` 1 and no `community_id` or correlation id from the services.
  The values are in the payload JSON. See [Envelope fields](#envelope-fields).
- **The `event-version` header is not a version check.** Consumers do not read it.
- **No shared concrete-event contract project.** `TSQR.Common` contains the base
  contract, but each service keeps its own copy of the records it uses. A shared
  assembly would let producer and consumer reference one definition.
- **Topology depends on configuration.** With `RabbitMq:DeclareTopology` false, the
  broker must already have the exchange, the queues and the bindings for each
  handler name. The consumer cannot detect a missing binding.

## 9. Adding a real integration event

1. Define a record that inherits `IntegrationEvent` and carries
   `[IntegrationEventName("...")]` with a name no other event uses.
2. Publish it from an in-transaction domain-event handler through
   `ICrossDomainEventBus`, following the created-event rule in section 6.
3. In each consuming service, register the consumer and its handler:
   `AddTsqrIntegrationEventConsumer`, `AddIntegrationEventHandler<TEvent, THandler>`,
   `IInboxStore` and `IInboxUnitOfWork`. Set `RabbitMq:Consumer:ServiceName`.
4. Write the handler's side effects through the same unit of work as the inbox,
   so the inbox row and the side effect commit together.
5. Create the consumer's inbox table in the service's schema, with a primary key
   on `(event_id, consumer)`. Add the change as an idempotent, additive script
   under `tsqr-deploy/infra/` and to the upgrade list in `tsqr-deploy/README.md`.
6. Add a retention job for the outbox and the inbox, and decide how a poison
   message is handled operationally.

## 10. File reference

| Path | Role |
|---|---|
| `tsqr-common/src/TSQR.Common/Messaging/IIntegrationEvent.cs` | Event contract and `IntegrationEvent` base record. |
| `tsqr-common/src/TSQR.Common/Messaging/IntegrationEventNameAttribute.cs` | Stable wire name attribute. |
| `tsqr-common/src/TSQR.Common/Messaging/IntegrationEventNames.cs` | Name lookup with the `FullName` and `Name` fallbacks. |
| `tsqr-common/src/TSQR.Common/Messaging/ICrossDomainEventBus.cs` | Publisher and consumer handler contracts. |
| `tsqr-common/src/TSQR.Common/Messaging/OutboxMessage.cs` | Persisted event envelope. |
| `tsqr-common/src/TSQR.Common/Messaging/IOutboxStore.cs` | Durable outbox store contract. |
| `tsqr-common/src/TSQR.Common/Messaging/OutboxCrossDomainEventBus.cs` | Serializes events and enqueues them. |
| `tsqr-common/src/TSQR.Common/Messaging/IIntegrationEventTransport.cs` | Transport adapter contract. |
| `tsqr-common/src/TSQR.Common/Messaging/IInboxStore.cs` | Consumer idempotency store contract. |
| `tsqr-common/src/TSQR.Common/Messaging/IInboxUnitOfWork.cs` | Transaction contract for the inbox and the handlers. |
| `tsqr-common/src/TSQR.Common.Messaging.RabbitMq/RabbitMqIntegrationEventTransport.cs` | RabbitMQ publisher transport. |
| `tsqr-common/src/TSQR.Common.Messaging.RabbitMq/RabbitMqServiceCollectionExtensions.cs` | `AddTsqrRabbitMqTransport`. |
| `tsqr-common/src/TSQR.Common.Messaging.RabbitMq/IntegrationEventConsumerServiceCollectionExtensions.cs` | `AddTsqrIntegrationEventConsumer` and `AddIntegrationEventHandler`. |
| `tsqr-common/src/TSQR.Common.Messaging.RabbitMq/IntegrationEventProcessor.cs` | Inbox transaction, handler invocation and the ack, retry or dead-letter outcome. |
| `tsqr-common/src/TSQR.Common.Messaging.RabbitMq/IntegrationEventHandlerRegistry.cs` | Stable name to event type mapping. |
| `tsqr-common/src/TSQR.Common.Messaging.RabbitMq/RabbitMqOptions.cs` | Broker connection options. |
| `tsqr-common/src/TSQR.Common.Messaging.RabbitMq/IntegrationEventConsumerOptions.cs` | Consumer service name, delivery limit and prefetch. |
| `tsqr-common/src/TSQR.Common.Messaging.RabbitMq/README.md` | Package setup, topology, delivery guarantees and an inbox example. |
| `tsqr-tool-lib/src/TSQR.ToolLibrary.Infrastructure/Persistence/Relational/Dapper/Outbox/DapperOutboxStore.cs` | PostgreSQL outbox store. |
| `tsqr-tool-lib/src/TSQR.ToolLibrary.Infrastructure/Persistence/Relational/Dapper/Inbox/DapperInboxStore.cs` | PostgreSQL inbox store (`processed_integration_events`). |
| `tsqr-tool-lib/src/TSQR.ToolLibrary.Infrastructure/Persistence/Relational/Dapper/Inbox/SqlInboxUnitOfWork.cs` | Inbox transaction over the SQL unit of work. |
| `tsqr-tool-lib/src/TSQR.ToolLibrary.WebApi/Messaging/OutboxPublisherService.cs` | Background publisher loop. |
| `tsqr-tool-lib/src/TSQR.ToolLibrary.WebApi/Messaging/ResilientIntegrationEventConsumer.cs` | Hosted consumer for tool-lib. |
| `tsqr-tool-lib/src/TSQR.ToolLibrary.Application/Events/PickupDueReminderOutboxHandler.cs` | Producer for `tool-library.pickup-due-reminder`. |
| `tsqr-tool-lib/src/TSQR.ToolLibrary.WebApi/Program.cs` | DI registration, including the transport and consumer. |
| `tsqr-deploy/infra/02-tool-library.sql` | `OutboxMessages` schema and pending index. |
| `tsqr-deploy/infra/12-tool-library-outbox.sql` | Retrofit of the `OutboxMessages` table and pending index. |
| `tsqr-tool-lib/tests/unit-tests/TSQR.ToolLibrary.Domain.UnitTests/OutboxCrossDomainEventBusTests.cs` | Serialization/enqueue test. |
| `tsqr-tool-lib/src/TSQR.ToolLibrary.Application/DomainEventOrchestrator.cs` | In-process domain-event dispatch and commit ordering. |
