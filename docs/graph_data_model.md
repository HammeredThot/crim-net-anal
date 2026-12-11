
# Graph Data Model

## AI-Powered Criminal Network Analysis System

- Version: 1.0
- Phase: 10 - Final Documentation
- Status: Implemented
- Database: Neo4j
- Graph analytics library: NetworkX
- Data source: Synthetic CSV records

## 1. Purpose

This document defines the implemented graph data model for the
AI-Powered Criminal Network Analysis System.

The application converts synthetic investigation records into
a graph of interconnected entities and relationships.

The graph supports entity exploration, relationship filtering,
path finding, centrality analysis and timeline analysis.

The system is an investigative decision-support tool.
It does not determine guilt or predict criminality.

## 2. Graph Model

The application uses a labeled property graph model.

The graph consists of:

- Nodes representing entities.
- Relationships connecting entities.
- Labels identifying entity types.
- Properties storing information.
- Unique identifiers distinguishing records.

Individual interaction events are preserved as separate
relationships, including repeated calls and transactions.

## 3. Common Properties

Every node and relationship contains:

| Property | Type | Required |
|---|---|---|
| id | String | Yes |
| case_id | String | Yes |

The combination of case_id and id identifies a record
within its respective node or relationship collection.

The initial investigation case is case_001.

## 4. Entity Types

### 4.1 Person

Represents a fictional individual.

ID prefix: P

| Property | Type | Required |
|---|---|---|
| id | String | Yes |
| case_id | String | Yes |
| name | String | Yes |
| age | Integer | No |
| occupation | String | No |

Example: P001, Arun, 25, Engineer.

### 4.2 Organization

Represents a company, business or other organization.

ID prefix: ORG

| Property | Type | Required |
|---|---|---|
| id | String | Yes |
| case_id | String | Yes |
| name | String | Yes |
| organization_type | String | No |

Example: ORG001, Orion Technologies, IT Company.

### 4.3 PhoneNumber

Represents a synthetic telephone number.

ID prefix: PH

| Property | Type | Required |
|---|---|---|
| id | String | Yes |
| case_id | String | Yes |
| number | String | Yes |
| provider | String | No |

Example: PH001, SYN-PHONE-001, Demo Telecom.

### 4.4 BankAccount

Represents a synthetic financial account.

ID prefix: ACC

| Property | Type | Required |
|---|---|---|
| id | String | Yes |
| case_id | String | Yes |
| account_number | String | Yes |
| bank_name | String | No |
| account_type | String | No |

Example: ACC001, SYN-ACC-001, Demo Bank, Savings.

### 4.5 Vehicle

Represents a vehicle.

ID prefix: V

| Property | Type | Required |
|---|---|---|
| id | String | Yes |
| case_id | String | Yes |
| registration_number | String | Yes |
| vehicle_type | String | No |
| model | String | No |
| color | String | No |

Example: V001, SYN-VEH-001, Car, Honda City, White.

### 4.6 Location

Represents a geographical place.

ID prefix: L

| Property | Type | Required |
|---|---|---|
| id | String | Yes |
| case_id | String | Yes |
| name | String | Yes |
| location_type | String | No |
| city | String | No |

Example: L001, Orion Warehouse, Warehouse, Fictional City.

## 5. Relationship Types

All relationships contain the common id and case_id
properties in addition to the properties listed below.

### 5.1 CALLED

Represents an individual phone call.

- ID prefix: C
- Source: PhoneNumber
- Target: PhoneNumber
- Direction: Caller to receiver

| Property | Type | Required |
|---|---|---|
| timestamp | DateTime | Yes |
| duration_seconds | Integer | Yes |

Example:

(PH001)-[:CALLED]->(PH002)

Each call is stored as a separate relationship.

### 5.2 TRANSFERRED

Represents an individual financial transaction.

- ID prefix: T
- Source: BankAccount
- Target: BankAccount
- Direction: Sender to receiver

| Property | Type | Required |
|---|---|---|
| timestamp | DateTime | Yes |
| amount_minor | Integer | Yes |
| currency | String | Yes |

Example:

(ACC001)-[:TRANSFERRED]->(ACC002)

Amounts are stored in minor currency units.

For INR, 500000 paise represents 5000 rupees.

### 5.3 MET

Represents a recorded meeting between two people.

- ID prefix: M
- Source: Person
- Target: Person
- Logical direction: Bidirectional

| Property | Type | Required |
|---|---|---|
| timestamp | DateTime | Yes |
| location_id | String | No |

Example:

(P001)-[:MET]-(P002)

If location_id is provided, it must reference an existing
Location node in the same case.

### 5.4 OWNS

Represents recorded ownership of an entity.

- ID prefix: OW
- Source: Person or Organization
- Target: PhoneNumber, BankAccount or Vehicle
- Direction: Owner to owned entity

| Property | Type | Required |
|---|---|---|
| since | Date | No |
| until | Date | No |

Example:

(P001)-[:OWNS]->(V001)

Ownership does not establish actual usage at a given time.

### 5.5 WORKS_FOR

Represents an employment relationship.

- ID prefix: W
- Source: Person
- Target: Organization
- Direction: Employee to organization

| Property | Type | Required |
|---|---|---|
| role | String | No |
| since | Date | No |
| until | Date | No |

Example:

(P001)-[:WORKS_FOR]->(ORG001)

### 5.6 TRAVELED_TO

Represents a recorded travel event.

- ID prefix: TR
- Source: Person
- Target: Location
- Direction: Person to destination

| Property | Type | Required |
|---|---|---|
| timestamp | DateTime | Yes |
| transport_mode | String | No |

Example:

(P001)-[:TRAVELED_TO]->(L001)

### 5.7 LOCATED_AT

Represents a recorded presence at a location.

- ID prefix: LA
- Source: Person, Organization or Vehicle
- Target: Location
- Direction: Entity to location

| Property | Type | Required |
|---|---|---|
| timestamp | DateTime | Yes |

Example:

(V001)-[:LOCATED_AT]->(L001)

### 5.8 ASSOCIATED_WITH

Represents a documented association.

- ID prefix: AS
- Source: Person or Organization
- Target: Person or Organization
- Logical direction: Bidirectional

| Property | Type | Required |
|---|---|---|
| association_type | String | Yes |
| recorded_at | DateTime | Yes |
| description | String | No |

Example:

(P001)-[:ASSOCIATED_WITH]-(P002)

Associations must be supported by source records.
They must not be automatically treated as evidence of guilt.

## 6. Relationship Schema Summary

| Source | Relationship | Target |
|---|---|---|
| PhoneNumber | CALLED | PhoneNumber |
| BankAccount | TRANSFERRED | BankAccount |
| Person | MET | Person |
| Person/Organization | OWNS | PhoneNumber/BankAccount/Vehicle |
| Person | WORKS_FOR | Organization |
| Person | TRAVELED_TO | Location |
| Person/Organization/Vehicle | LOCATED_AT | Location |
| Person/Organization | ASSOCIATED_WITH | Person/Organization |

## 7. Identifier Conventions

### Entity IDs

| Entity | Prefix | Example |
|---|---|---|
| Person | P | P001 |
| Organization | ORG | ORG001 |
| PhoneNumber | PH | PH001 |
| BankAccount | ACC | ACC001 |
| Vehicle | V | V001 |
| Location | L | L001 |

### Relationship IDs

| Relationship | Prefix | Example |
|---|---|---|
| CALLED | C | C001 |
| TRANSFERRED | T | T001 |
| MET | M | M001 |
| OWNS | OW | OW001 |
| WORKS_FOR | W | W001 |
| TRAVELED_TO | TR | TR001 |
| LOCATED_AT | LA | LA001 |
| ASSOCIATED_WITH | AS | AS001 |

IDs are stored as strings.

Node IDs must be unique across all entity types within
a case.

Relationship IDs must be unique across all relationship
types within a case.

## 8. Case Isolation

Every node and relationship belongs to a case.

Example:

- case_001 / P001
- case_002 / P001

These identifiers represent separate records.

Relationships must not connect entities from different cases.

All database queries and analytical operations must be
restricted to the selected case.

Case identifiers provide logical data separation but do not
replace authentication or access control.

## 9. CSV Dataset Structure

The implemented dataset contains fourteen CSV files.

    data/
        case_001/
            nodes/
                persons.csv
                organizations.csv
                phone_numbers.csv
                bank_accounts.csv
                vehicles.csv
                locations.csv
            relationships/
                calls.csv
                transactions.csv
                meetings.csv
                ownerships.csv
                employment.csv
                travel.csv
                location_records.csv
                associations.csv

The first six files represent entities.
The remaining eight files represent relationships.

## 10. CSV Column Definitions

### Entity Files

persons.csv:

    id,name,age,occupation

organizations.csv:

    id,name,organization_type

phone_numbers.csv:

    id,number,provider

bank_accounts.csv:

    id,account_number,bank_name,account_type

vehicles.csv:

    id,registration_number,vehicle_type,model,color

locations.csv:

    id,name,location_type,city

### Relationship Files

calls.csv:

    id,caller_id,receiver_id,timestamp,duration_seconds

transactions.csv:

    id,sender_id,receiver_id,timestamp,amount_minor,currency

meetings.csv:

    id,person1_id,person2_id,timestamp,location_id

ownerships.csv:

    id,owner_id,owned_id,since,until

employment.csv:

    id,person_id,organization_id,role,since,until

travel.csv:

    id,person_id,location_id,timestamp,transport_mode

location_records.csv:

    id,entity_id,location_id,timestamp

associations.csv:

    id,source_id,target_id,association_type,recorded_at,description

The case_id property is assigned during data processing
using the selected case identifier.

## 11. Data Validation Rules

- Required properties must not be empty.
- IDs must follow their entity or relationship conventions.
- IDs must be unique within their respective case and collection.
- Relationship endpoints must exist.
- Endpoint entity types must match the relationship schema.
- Relationship endpoints must belong to the same case.
- Age must be a non-negative integer when provided.
- Call duration must be a non-negative integer.
- Transaction amount must be a positive integer.
- Initial transactions use INR.
- Phone, account and registration identifiers must be synthetic.
- Timestamps must follow ISO 8601 with a timezone offset.
- Date values must follow YYYY-MM-DD.
- End dates must not precede start dates.
- Optional empty properties are treated as missing values.
- Exact duplicate records must not create duplicate graph records.
- Conflicting records with the same ID must be reported.
- Repeated events with distinct IDs must be preserved.

Example timestamp:

    2026-01-01T10:30:00+05:30

## 12. Relationship Direction

CALLED and TRANSFERRED preserve their original event direction.

OWNS, WORKS_FOR, TRAVELED_TO and LOCATED_AT also have
meaningful directions.

MET and ASSOCIATED_WITH are logically bidirectional.

For these symmetric relationships, one relationship is stored
using a consistent endpoint ordering.

Neo4j queries may traverse these relationships in either
direction.

## 13. CSV-to-Graph Mapping Example

persons.csv:

    id,name,age,occupation
    P001,Arun,25,Engineer
    P002,Rahul,28,Accountant

phone_numbers.csv:

    id,number,provider
    PH001,SYN-PHONE-001,Demo Telecom
    PH002,SYN-PHONE-002,Demo Telecom

ownerships.csv:

    id,owner_id,owned_id,since,until
    OW001,P001,PH001,2024-01-01,
    OW002,P002,PH002,2024-03-01,

calls.csv:

    id,caller_id,receiver_id,timestamp,duration_seconds
    C001,PH001,PH002,2026-01-01T10:30:00+05:30,120
    C002,PH001,PH002,2026-01-01T14:00:00+05:30,180

Result:

- Two Person nodes.
- Two PhoneNumber nodes.
- Two OWNS relationships.
- Two CALLED relationships.
- Four total nodes.
- Four total relationships.

## 14. Data Processing and Import Order

1. Read entity CSV files.
2. Validate and normalize entity records.
3. Read relationship CSV files.
4. Validate relationship records and references.
5. Report invalid and conflicting records.
6. Create validated entity nodes.
7. Create validated relationships.
8. Verify graph contents.

Data processing was implemented in Phase 3.

Neo4j graph construction was implemented in Phase 4.

## 15. Graph Analytics Strategy

Neo4j preserves individual relationship events.

NetworkX is used for graph analytics.

Depending on the analytical operation, a derived graph may
aggregate repeated relationships into a single connection.

Possible aggregated properties include:

- call_count
- total_duration_seconds
- transaction_count
- total_amount_minor

Monetary amounts must only be aggregated within the same currency.

Degree centrality measures direct connectivity.

Betweenness centrality measures how frequently a node lies
on shortest paths between other nodes.

Analytical graph direction, relationship filters, aggregation
rules and weight interpretation must be explicitly defined.

Centrality scores do not establish guilt, intent or criminality.

## 16. Ethical and Safety Constraints

- Use synthetic data during development.
- Do not use real investigation records.
- Do not store real personal or financial identifiers.
- Do not infer guilt from graph connectivity.
- Do not predict individual criminal behavior.
- Distinguish recorded facts from analytical observations.
- Present analytical results with appropriate limitations.

## 17. Implemented Analytical Extensions

- Directed and undirected shortest path analysis.
- Degree and betweenness centrality.
- Financial transaction and chain analysis.
- Timeline analysis and temporal graph filtering.
- Louvain community detection.
- Statistical anomaly detection.
- NLP entity and relationship extraction.

NLP results remain separate from the stored investigation graph until independently reviewed. Automatic graph insertion is not implemented.

## 18. Implementation Status

The graph schema is implemented in Neo4j and integrated with the data processing pipeline, FastAPI backend and React frontend.

The reference synthetic dataset contains 98 nodes and 322 relationships.

Changes must be documented and reflected in the relevant dataset, validation logic, database and application components.

## 19. Future Extensions

- Additional entity and relationship types.
- Flexible dataset schemas.
- Improved contextual relationship extraction.
- Explainable AI-assisted graph exploration.
- Large-scale graph performance optimization.
- Authentication, authorization and audit logging.