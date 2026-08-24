# Leave Type Management

| | |
|---|---|
| **ID** | US-001 |
| **Feature** | F-01 — Comprehensive Leave Management System |
| **Epic** | EP-001 — Multi-type Leave Support |
| **Status** | Draft |
| **Date** | 2026-08-24 |

## Background

Part of feature *Comprehensive Leave Management System*.

## Acceptance Criteria

### Story

- [ ] Given the employee accesses the leave management system, when they apply for leave, then the system should display available leave types.
- [ ] Then the page shows the leave calendar and team schedules.
- [ ] Then leave balance is visible before submission.
- [ ] Then auto-deduction from balance occurs post approval (NFR: within 1 second of approval).

### Epic

- [ ] Given an employee, when they apply for leave, then the system should display a calendar for integration and show available leave types.
- [ ] Given a manager, when they receive a leave request, then they should approve or reject it with the option to add comments.
- [ ] Given the system, when leave is approved, then it automatically deducts from the employee's leave balance.

## Proposed Solution

### Functional Specification

## S-01

### Purpose  
The purpose of this specification is to outline the functional requirements for the Leave Management and Notification Service to enable employees to select and apply for various leave types, manage leave balances, and automate leave deduction upon approval.

### Scope  
This specification covers the capabilities of the Leave Management and Notification Service related to the application and management of leave types, showcasing leave balances, display of leave calendars and team schedules, and automatic balance deductions post-approval.

### Non-Goals  
- Does not include user authentication and authorization processes.  
- Does not manage external calendar integration beyond internal display.  
- Does not provide detailed approval workflows or policies.  
- Does not handle notifications outside of immediate approval acknowledgment.  
- Does not address long-term leave planning or forecasting.  

### Key Entities  
- **LeaveApplication**: Includes attributes such as leaveType (string), startDate (date), endDate (date), and status (string).  
- **Employee**: Related entities include leaveBalance (integer) and teamSchedule (list of dates).  
- **LeaveBalance**: Associated with employeeId (integer) and balance (integer).  
- **LeaveType**: Attributes include typeName (string) and eligibilityCriteria (string).

### Functional Requirements  

**FR-001**: The system SHALL display all available leave types an employee can apply for when accessing the leave application page.  
**FR-002**: The system SHALL display the leave calendar for the employee.  
**FR-003**: The system SHALL show team schedules to the employee.  
**FR-004**: The system MUST display the current leave balance before submission of a leave application.  
**FR-005**: The system MUST automatically deduct the leave balance within 1 second of leave approval.  
**FR-006**: The system SHALL prevent submission if leave balance is insufficient for requested leave.

### Assumptions Propagation  
- **A-001**: Employees are authenticated and have access to the leave management system. (Affects: FR-001 to FR-006).  
- **A-002**: The system currently tracks and updates leave balances for each employee. (Affects: FR-004, FR-005, FR-006).

### Success Criteria  
- **SC-001**: Leave application options display successfully with response time less than or equal to 2 seconds.  
- **SC-002**: Leave balance deduction time must be less than or equal to 1 second after approval.  
- **SC-003**: User error messages for insufficient leave balance display within 1 second.  

### Priority Levels  
- P1: FR-001, FR-004, FR-005  
- P2: FR-002, FR-003, FR-006  

### Edge Cases  

**EC-001**: Given an employee accesses the leave management system without sufficient balance, when they attempt to apply for leave, then an error message indicating insufficient leave balance should be displayed.  

**EC-002**: Given an employee accesses the system during a systems downtime period, when they attempt to view the leave calendar, then a notification about unavailability should be displayed.  

**EC-003**: Given an approved leave request, when the balance deduction fails due to a system error, then a corrective action notification must be sent to the administrator.  

### Independent Testability  
- Preconditions: Employee account setup, leave types configured, existing leave balance available.  
- Action: Employee applies for annual leave.  
- Outcome: The system displays available leave types, leave calendar, team schedules, shows leave balance, and deducts balance upon approval without errors.

---

## S-02

### Purpose
This specification details the requirements for the Calendar Integration Service to support leave type selection and management for employees.

### Scope
The spec covers the integration of leave type selection, leave calendar display, balance management, and approval processing for the Calendar Integration Service.

### Non-Goals
1. UI/UX design considerations
2. Authentication and authorization mechanisms
3. Managing leave requests for non-integration scenarios
4. Detailed error messaging and localization
5. Logging and monitoring practices

### Key Entities
- **Employee**: An object with attributes `employee_id` (string) and `leave_balance` (float).
- **LeaveType**: An object with attributes `type_id` (string), `name` (string), and `max_days` (integer).
- **LeaveApplication**: An object with attributes `application_id` (string), `employee_id` (string), `type_id` (string), and `status` (string).
- **CalendarEvent**: An object related to `LeaveApplication`, representing leave data in the calendar system.

### Functional Requirements
- FR-001: Calendar Integration Service SHALL display available leave types when an employee initiates a leave application.
- FR-002: Calendar Integration Service SHALL present the leave calendar and team schedules upon leave application access.
- FR-003: Calendar Integration Service SHALL show the employee's current leave balance prior to leave application submission.
- FR-004: Calendar Integration Service MUST auto-deduct leave balance within 1 second after leave approval.

### Assumptions
- A-001: Employees are authenticated before accessing the leave management system. (Affects FR-001, FR-002)
- A-002: Leave types are predefined and stored within the system. (Affects FR-001)
- A-003: The leave calendar data is synchronized with an external calendar system. (Affects FR-002)
- A-004: Approval processes are handled externally but trigger a confirmation that the system can listen to. (Affects FR-004)

### Success Criteria
- SC-001: System response time for displaying leave types shall be at most 2 seconds from initiation.
- SC-002: Leave balance deduction operation executes within 1 second after approval, success rate equals 100%.
- SC-003: Employee leave balance display accuracy equals 100%.

### Priority Levels
- Acceptance Criterion 1: P1
- Acceptance Criterion 2: P1
- Acceptance Criterion 3: P1
- Acceptance Criterion 4: P1

### Edge Cases
- EC-001: Given the employee has no leave balance, when a leave type is selected, then the system rejects the submission with a message indicating insufficient balance.
- EC-002: Given the leave calendar system is unavailable, when accessing the leave calendar, then the system informs the user and logs an error.
- EC-003: Given a leave type is deactivated after display, when the employee submits the request, then the system informs the user of invalid selection.
- EC-004: Given multiple simultaneous approvals, when updating balances, then the system must handle concurrency without error.

### Independent Testability
- Preconditions: Employee is authenticated, leave types are loaded.
- Action: Employee accesses leave application feature.
- Observable Outcome: Leave types, calendar, and balance displayed correctly. Leave balance deduction on approval occurs within 1 second without error.

### Context

- **Service**: Calendar Integration Service
- **Story**: Leave Type Management
- **Feature**: Comprehensive Leave Management System
- **Acceptance Criteria Count**: 4

### Technical Design

## S-01

# Technical Design Specification

## 1. Contracts & Interfaces

### API Contracts

#### GET /api/v1/leaves

- **Description**: Retrieve available leave types for the employee.
- **Response**: 200 OK, application/json with attribute `leaveTypes` containing a list of leave type objects with `typeName` and `eligibilityCriteria`.

#### GET /api/v1/user-balance/{userId}

- **Description**: Fetch the current leave balance for an employee.
- **Response**: 200 OK, application/json with attributes: `leaveBalance`.

#### POST /api/v1/leaves

- **Request**: application/json with attributes: `leaveType`, `startDate`, `endDate`.
- **Response**: 202 Accepted if request is successfully queued for approval.

#### POST /api/v1/leaves/{leaveId}/approve

- **Description**: Approves a leave request and triggers leave balance deduction.
- **Response**: 200 OK on successful approval and balance update; 409 Conflict if balance is insufficient.

#### GET /api/v1/team-schedule/{userId}

- **Description**: Get team schedule for the employee's team.
- **Response**: 200 OK, application/json with attribute `teamSchedule` listing dates.

### Data Model Changes

- **LeaveApplication Table**: 
  - Columns: `leaveType` (VARCHAR), `startDate` (DATE), `endDate` (DATE), `status` (VARCHAR).
  - Indexes: (`leaveType`, `status`) to optimize query for leave status checks.

- **Employee Table**:
  - Columns: `leaveBalance` (INTEGER).
  - Indexes: on `employeeId` for efficient lookup.

- **LeaveType Table**:
  - Columns: `typeName` (VARCHAR), `eligibilityCriteria` (VARCHAR).
  - Unique index on `typeName`.

## 2. Test Strategy

### Test Cases

#### Contract Tests

1. **GET /api/v1/leaves**: Verify response structure matches contract. Ensure `leaveTypes` array includes valid `typeName` and `eligibilityCriteria`.

2. **GET /api/v1/user-balance/{userId}**: Verify response structure with correct `leaveBalance` fetched according to employee ID.

3. **POST /api/v1/leaves**: Validate request acceptance with a correctly structured JSON object for leave submission.

4. **POST /api/v1/leaves/{leaveId}/approve**: 
   - Balance is correctly deducted upon approval.
   - Verify 409 Conflict response for insufficient leave balance.

### Testing Framework

- **JUnit** for unit tests.
- **Mockito** for mocking dependencies.
- **Spring Test** for integration tests involving service and controller layers.

## 3. Implementation Approach

### Core Logic

- **LeaveApplicationController.java**:
  - Method `displayLeaveTypes()` for handling GET /api/v1/leaves.
  - Method `requestLeave(NewLeaveRequest request)` for managing POST /api/v1/leaves.
  - Method `approveLeave(Long leaveId)` for handling POST /api/v1/leaves/{leaveId}/approve.

- **LeaveProcessingService.java**:
  - Method `approveLeaveRequest(Long leaveId)`: Checks leave balance using `LeaveBalanceRepository`, updates the balance, and changes leave status.

- **Inter-Service Calls**:
  - Use **async task executor** for processing leave requests and approval to ensure performance targets.

### ADR Documentation

#### ADR-001: Use of JPA for ORM

- **Context**: Efficient mapping between Java classes and database tables is required.
- **Decision**: JPA chosen to simplify data access.
- **Rationale**: Reduces boilerplate code and integrates seamlessly with Spring.
- **Alternative**: Use of JDBC, rejected due to verbosity and manual mapping overhead.

#### ADR-002: Async Processing for Leave Approval

- **Context**: Meet FR-005 requirements for balance deduction within 1 second.
- **Decision**: Implement async processing with Spring's `@Async`.
- **Rationale**: Ensures quick response time and performance.
- **Alternative**: Synchronous processing, would violate timing constraints.

### Simplicity Gate Assessment

**Rating**: Appropriate

- Each component within the design directly maps to a functional requirement ensuring adequate implementation without over-engineering.

### Affected Services and API Changes

- **Service**: Leave Management and Notification Service
- Adjustments primarily affect internal processing and response logic for existing endpoints.

---

## S-02

## Technical Design Specification for Calendar Integration Service

### Contracts & Interfaces

#### API Contracts
1. **GET /leave-types**
   - Description: Retrieve available leave types.
   - Response: 
     - Status: 200 OK
     - Body: List of `LeaveType` objects - `type_id`, `name`, `max_days`. Adheres to SC-001.
   
2. **GET /leave-balance/{employee_id}**
   - Description: Retrieve current leave balance for an employee.
   - Response:
     - Status: 200 OK
     - Body: `leave_balance` for the employee. Supports FR-003.

3. **GET /leave-calendar/{employee_id}**
   - Description: Retrieve the leave calendar and team schedules.
   - Response:
     - Status: 200 OK (or appropriate error code if unavailable)
     - Body: Leave calendar data. Integrates with Google Calendar API. Supports FR-002.

4. **POST /approve-leave/{application_id}**
   - Description: Process leave approval and update leave balance.
   - Response:
     - Status: 202 Accepted upon approval confirmation.
   - Trigger: Deducts leave balance upon callback from approval process. Supports FR-004.

#### Database Schema
1. **Employee Table**
   - Columns: `employee_id` (PK), `leave_balance` (FLOAT), index on `employee_id`.
   
2. **LeaveType Table**
   - Columns: `type_id` (PK), `name`, `max_days`, index on `type_id`.

3. **LeaveApplication Table**
   - Columns: `application_id` (PK), `employee_id`, `type_id`, `status`, index on `application_id`, `employee_id`.

### Test Strategy

#### Test Cases
1. **GET /leave-types**
   - Validate: Response time, data accuracy against predefined leave types. Ensures response time within 2 seconds (SC-001).

2. **GET /leave-balance/{employee_id}**
   - Validate: Leave balance correctness. Target 100% accuracy (SC-003).

3. **GET /leave-calendar/{employee_id}**
   - Validate: Calendar data retrieval even under failure conditions (EC-002).

4. **POST /approve-leave/{application_id}**
   - Validate: Auto-deduction operation and concurrency handling (EC-004). Ensures balance deduction upon approval is within 1 second (SC-002).

- **Test Framework**: `pytest` for unit and integration tests. Mock Google Calendar API interactions where necessary.

### Implementation Approach

1. **Class Definitions**
   - `LeaveTypeService`: Manages leave types.
     - Methods: `get_leave_types()`
   - `EmployeeService`: Manages employee-related queries.
     - Methods: `get_leave_balance(employee_id)`, `deduct_leave_balance(employee_id, days)`
   - `LeaveApplicationService`: Handles leave applications.
     - Methods: `approve_leave(application_id)`, `get_leave_calendar(employee_id)`

2. **Core Implementation Logic**
   - **Leave Balance Deduction**: Uses transactional locks to ensure concurrent updates do not cause race conditions during balance deduction. Implemented in `approve_leave()`.
   - **Calendar Integration**: Uses Google Calendar API Client within `get_leave_calendar()` to fetch and display leave data.

### Inter-service Calls and Async Patterns
- Approval processing via external callback listener for `/approve-leave/{application_id}`. Uses Python's `asyncio` to handle asynchronous updates on leave balance deduction post-approval. 

### Architectural Decision Records

#### ADR-001: Use of `asyncio` for Leave Balance Deduction
- **Context**: Need to handle concurrent leave approvals and deductions without error.
- **Decision**: Use Python `asyncio` for asynchronous processing and transactional integrity.
- **Rationale**: Best fits concurrency handling for leave balance updates.
- **Alternatives Considered**: Synchronous processing was rejected due to performance concerns under high load.

### Simplicity Gate Assessment
- **Rating**: Appropriate. All FRs are covered by specific endpoints and class methods.

### Affected Services and API Changes
- Affected Service: Calendar Integration Service.
- API Changes: New endpoints for leave types, balance retrieval, calendar integration, and approval processing introduced.

This technical design ensures the Calendar Integration Service is robust, meets performance criteria, and effectively integrates with external calendar systems for comprehensive leave management.

## Affected Services

- `S-01`
- `S-02`

## API Changes

| Service | Endpoint | Method | Change |
|---------|----------|--------|--------|
| `S-01` | `/api/v1/leaves` | POST | modification |
| `S-01` | `/api/v1/leaves/{leaveId}/approve` | POST | modification |
| `S-02` | `GET /` | GET | Modification to include query for leave types and balance data integration |

## Open Questions / Gaps

_No gaps identified._