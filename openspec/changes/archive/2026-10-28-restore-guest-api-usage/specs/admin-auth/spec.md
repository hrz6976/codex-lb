## MODIFIED Requirements

### Requirement: Dashboard guest access is read-only

Guests SHALL have read-only dashboard access, including API-key inventory, trends and seven-day usage. Reads MUST omit plaintext keys and mask usage emails for principals without account write access. Conversation archives and conversation-ID log filters require admin access. Password-authenticated admins, trusted-header admins, disabled-auth and local bootstrap admins retain read and write access.

#### Scenario: Guest can read dashboard APIs
- **WHEN** guest access is enabled and a guest principal requests a guest-safe dashboard GET endpoint
- **THEN** the request succeeds using read-only dashboard access
- **AND** the session response identifies the principal as `guest`
- **AND** the session response includes `read` and `api_keys:read:all` without write permissions

#### Scenario: Guest cannot mutate dashboard state
- **WHEN** guest access is enabled and a guest principal requests a dashboard mutating endpoint
- **THEN** the system returns HTTP 403 with error code `read_only_access`
- **AND** no dashboard state is changed

#### Scenario: Guest cannot read conversation archives
- **WHEN** a guest principal requests any conversation-archive endpoint
- **THEN** the system returns HTTP 403 with error code `admin_access_required`
- **AND** no archive file metadata, payload, headers, or other archive record data is returned

#### Scenario: Guest cannot filter request logs by conversation identifier
- **WHEN** a guest principal requests request logs with the dedicated `conversation_id` filter
- **THEN** the system returns HTTP 403 with error code `admin_access_required`
- **AND** no filtered rows, request count, or aggregated conversation cost is returned

#### Scenario: Guest inspects API-key usage
- **WHEN** a guest opens the APIs page
- **THEN** the default comparison shows `7 days` usage and allows switching to Lifetime
- **AND** key creation, editing, regeneration and deletion controls are unavailable
- **AND** the API rejects key mutations with HTTP 403
