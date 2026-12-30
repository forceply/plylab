## ADDED Requirements
### Requirement: Missing facts and typed query refusal
PlyLab SHALL independently verify shared query truth for representable missing facts and typed query errors.
#### Scenario: Missing ratings and Boolean composition
- **GIVEN** lawful synthetic records with present, explicitly unknown, and absent ratings
- **WHEN** applicable drivers execute paginated rating, metadata and position Boolean queries
- **THEN** independently expected ordered membership and exact totals SHALL agree and unknown SHALL not become true under negation.
#### Scenario: Invalid or cancelled request
- **GIVEN** a cursor from a different query, a pre-cancelled operation or an invalid leaf behind a true branch
- **WHEN** the driver is queried
- **THEN** the specific refusal SHALL occur and not masquerade as empty success.
