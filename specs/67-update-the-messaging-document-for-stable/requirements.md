# Requirements

- REQ-1 (ubiquitous): The messaging document shall describe the stable event name from IntegrationEventNameAttribute, the IntegrationEventNames.For lookup and the IIntegrationEvent.EventVersion field.
- REQ-2 (event): When an integration event has no IntegrationEventNameAttribute, the messaging document shall state that IntegrationEventNames.For falls back to the CLR full name.
- REQ-3 (ubiquitous): The messaging document shall state that the outbox message carries EventVersion, CommunityId and CorrelationId and that EventType holds the stable event name.
- REQ-4 (ubiquitous): The messaging document shall describe the RabbitMQ transport, the integration event consumer and the inbox contracts.
- REQ-5 (unwanted): If the messaging document describes the transport, then the messaging document shall not call the RabbitMQ transport a placeholder.
- REQ-6 (ubiquitous): The messaging document shall state the rule that a created event is raised only after the aggregate has its database id.
- REQ-7 (unwanted): If a statement in the messaging document contradicts the TSQR.Common 1.10.0 code, then the messaging document shall be corrected so that the statement agrees with the code.
