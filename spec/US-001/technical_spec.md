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