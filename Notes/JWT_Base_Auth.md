# JWT Authentication (JSON Web Token Authentication)

## 2.1 Introduction

JWT (JSON Web Token) Authentication is a token-based authentication mechanism in which a server generates a digitally signed token after successfully verifying a user's credentials.

The client stores the token and sends it with subsequent requests to access protected API endpoints.

The server validates the token's signature and claims to determine whether the request is authenticated.

JWT is commonly used in REST APIs, microservices, web applications, and distributed systems.

**Important:** JWT is a token format, not an authentication protocol by itself. It is commonly used to implement authentication and authorization.

## 2.2 Why JWT Authentication Is Used

JWT Authentication is commonly used when:

- Securing REST APIs.
- Building stateless authentication systems.
- Developing microservices.
- Authenticating mobile and web applications.
- Implementing Single Page Applications (SPA).
- Supporting distributed backend architectures.
- Implementing access-token and refresh-token mechanisms.

## 2.3 What Is a JWT?

A JSON Web Token is a compact, URL-safe token format used to transfer claims between two parties.

A JWT consists of three parts:

1. Header
2. Payload
3. Signature

These three parts are separated by dots (`.`).

### JWT Structure

```text
xxxxx.yyyyy.zzzzz
```

General format:

```text
Header.Payload.Signature
```

Example:

```text
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9
.
eyJzdWIiOiIxMDEiLCJleHAiOjE3NjMyODAwMDB9
.
SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c
```

A JWT is generally signed, not encrypted.

Therefore, anyone possessing an ordinary signed JWT can decode its header and payload. Never store passwords, secrets, or sensitive personal information in the payload.

## 2.4 Components of JWT

### 1. Header

The header contains information about the token type and signing algorithm.

Example:

```json
{
    "alg": "HS256",
    "typ": "JWT"
}
```

Common signing algorithms:

| Algorithm | Description |
|---|---|
| HS256 | HMAC using SHA-256 and a shared secret |
| HS384 | HMAC using SHA-384 and a shared secret |
| HS512 | HMAC using SHA-512 and a shared secret |
| RS256 | RSA using SHA-256 with public/private keys |
| ES256 | ECDSA using P-256 and SHA-256 |

### 2. Payload

The payload contains claims, which are statements about the user or token.

Example:

```json
{
    "sub": "101",
    "username": "admin",
    "role": "admin",
    "iat": 1763276400,
    "exp": 1763277300
}
```

Common JWT claims:

| Claim | Meaning |
|---|---|
| sub | Subject; identifies the user |
| iss | Issuer; identifies who issued the token |
| aud | Audience; identifies the intended recipient |
| exp | Expiration time |
| iat | Issued-at time |
| nbf | Not-before time |
| jti | Unique token identifier |

Claims can be registered, public, or private.

### 3. Signature

The signature ensures that the token has not been modified after it was issued.

For an HS256 token, the conceptual signing operation is:

```text
HMAC-SHA256(
    Base64Url(Header) + "." + Base64Url(Payload),
    Secret_Key
)
```

The server uses the appropriate secret or public key to verify the signature.

If someone modifies the payload without generating a valid signature, verification fails.

**Important:** A valid signature does not automatically mean that every claim is appropriate. The server must also validate expiration, issuer, audience, token purpose, and other relevant claims.

## 2.5 How JWT Authentication Works

The authentication process involves the following steps:

1. **User Login:** The client sends its username and password to the server.
2. **Credential Verification:** The server verifies the submitted credentials against the stored password hash.
3. **Token Generation:** If authentication succeeds, the server generates a signed JWT.
4. **Token Response:** The server returns the access token to the client.
5. **Token Storage:** The client stores the token using an appropriate secure storage strategy.
6. **Subsequent Requests:** The client sends the access token in the HTTP Authorization header.
7. **Token Extraction:** The server extracts the token from the Authorization header.
8. **Signature Verification:** The server verifies the JWT signature.
9. **Claim Validation:** The server checks expiration and other required claims.
10. **Authentication Success:** If the token is valid, the server allows access to protected resources.

## 2.6 JWT Authentication Flow

```text
             CLIENT
                |
                v
        Enter Username
          & Password
                |
                v
          POST /login
                |
                v
          SERVER
                |
                v
       Verify Credentials
                |
          +-----+-----+
          |           |
       Invalid       Valid
          |           |
          v           v
      401 Error   Generate JWT
                      |
                      v
                Sign JWT
                      |
                      v
                Return Token
                      |
                      v
                    CLIENT
                      |
                      v
              Store Access Token
                      |
                      v
             GET /protected
                      |
                      v
          Authorization: Bearer JWT
                      |
                      v
                   SERVER
                      |
                      v
             Verify JWT Signature
                      |
                      v
              Validate JWT Claims
                      |
                 +----+----+
                 |         |
               Valid     Invalid
                 |         |
                 v         v
           Access Granted 401 Error
```

## 2.7 HTTP Request and Response Example

### Step 1: Login Request

The client sends credentials in the request body.

```http
POST /login HTTP/1.1
Content-Type: application/json

{
    "username": "admin",
    "password": "password123"
}
```

### Step 2: Server Response

After verifying credentials, the server generates an access token.

```http
HTTP/1.1 200 OK
Content-Type: application/json
```

Response:

```json
{
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "bearer"
}
```

### Step 3: Access Protected Resource

The client sends the access token through the Authorization header.

```http
GET /api/users HTTP/1.1
Host: example.com
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

### Step 4: Server Validates Token

The server:

- Extracts the token.
- Verifies its signature.
- Checks expiration.
- Validates required claims.
- Identifies the associated user.
- Grants or denies access.

## 2.8 Access Token

An Access Token is a short-lived credential used to access protected API endpoints.

Characteristics:

- Usually has a short expiration time.
- Contains claims identifying the user and token purpose.
- Is sent with protected API requests.
- Is validated by the backend.
- Should not be accepted after expiration.

Example payload:

```json
{
    "sub": "101",
    "type": "access",
    "iat": 1763276400,
    "exp": 1763277300
}
```

Example Authorization header:

```http
Authorization: Bearer ACCESS_TOKEN
```

Typical access-token lifetime: 5–30 minutes, depending on application requirements.

## 2.9 Refresh Token

A Refresh Token is a longer-lived credential used to obtain a new access token without requiring the user to enter their credentials again.

When the access token expires, the client sends the refresh token to the refresh endpoint.

If the refresh token is valid, the server generates a new access token.

Characteristics:

- Usually has a longer lifetime than an access token.
- Is used to obtain new access tokens.
- Should be protected more carefully than access tokens.
- Can be revoked by the server when stored in a server-side session or token store.

A refresh token can be implemented as a JWT or as an opaque random token.

**Example architecture:** Use a JWT access token and an opaque refresh token stored in an HttpOnly cookie, with only its cryptographic hash stored in the database.

## 2.10 Access Token vs Refresh Token

| Feature | Access Token | Refresh Token |
|---|---|---|
| Purpose | Access protected APIs | Obtain new access tokens |
| Lifetime | Short-lived | Longer-lived |
| Format | Commonly JWT | JWT or opaque token |
| Usage | Sent with API requests | Sent to refresh endpoint |
| Storage | Appropriate client-side secure storage | Preferably protected HttpOnly cookie in browser applications |
| Database storage | Often not required for basic JWT validation | Commonly stored as a hash for revocation and rotation |
| Revocation | Requires additional mechanisms for immediate revocation | Can be revoked using server-side records |

**Important:** Access tokens and refresh tokens are distinguished by their purpose, not necessarily by their format.

## 2.11 Refresh Token Rotation

Refresh Token Rotation is a security mechanism in which the server issues a new refresh token every time an existing refresh token is successfully used.

The previous refresh token is revoked.

Example:

```text
Initial Login
     |
     v
Access Token A1 + Refresh Token R1
     |
     v
Access Token Expires
     |
     v
POST /refresh
     |
     v
Validate R1
     |
     v
Revoke R1
     |
     v
Generate A2 + R2
     |
     v
Return A2 and Set R2 Cookie
```

Advantages:

- Reduces the useful lifetime of a stolen refresh token.
- Helps detect refresh-token reuse.
- Allows server-side session management.
- Supports token revocation.

### Refresh Token Reuse Detection

Suppose:

1. The client receives refresh token R1.
2. R1 is exchanged for R2.
3. R1 is revoked.
4. Someone attempts to use R1 again.

The server detects that R1 has already been used.

Depending on the implementation, the server can revoke the associated token family or session.

## 2.12 JWT Storage

JWT storage depends on the application architecture.

Common approaches:

| Storage | Description |
|---|---|
| Memory | Stores access tokens in application memory |
| HttpOnly Cookie | Browser stores the token in a cookie inaccessible to JavaScript |
| Session Storage | Stores tokens for the lifetime of a browser tab |
| Local Storage | Persists tokens across browser sessions but is accessible to JavaScript |

Security considerations:

- Avoid storing sensitive long-lived credentials in JavaScript-accessible storage.
- Use HttpOnly cookies when appropriate for browser-based applications.
- Configure Secure and SameSite cookie attributes.
- Implement CSRF protection when cookie authentication requires it.
- Protect tokens during transmission using HTTPS.

## 2.13 JWT Security Features

### 13.1 Signature Verification

Always verify the token signature before trusting its claims.

### 13.2 Token Expiration

Use the `exp` claim to limit how long an access token remains valid.

### 13.3 Algorithm Validation

Use an explicit list of accepted algorithms.

Never blindly trust the algorithm specified by an incoming token.

### 13.4 Issuer Validation

Validate the `iss` claim to ensure the token was issued by the expected authority.

### 13.5 Audience Validation

Validate the `aud` claim to ensure the token is intended for your application or API.

### 13.6 Token Purpose Validation

Distinguish access tokens from refresh tokens.

For example:

```json
{
    "sub": "101",
    "type": "access"
}
```

The backend should reject a refresh token when an access token is required.

### 13.7 HTTPS

Always use HTTPS to protect tokens during transmission.

### 13.8 Secure Secret Management

Keep signing secrets and private keys outside source code.

Use environment variables or a dedicated secrets-management system.

## 2.14 Common JWT Security Attacks

| Attack | Description |
|---|---|
| Token Theft | An attacker obtains a valid token and impersonates its owner. |
| Token Tampering | An attacker modifies JWT claims or other token contents. |
| Algorithm Confusion | An implementation incorrectly handles JWT signing algorithms. |
| Replay Attack | An attacker reuses a previously captured valid token. |
| Weak Secret Attack | An attacker guesses a weak signing secret. |
| Token Leakage | Tokens are exposed through logs, URLs, browser storage, or other insecure channels. |
| CSRF | An attacker abuses automatically attached authentication cookies to submit unwanted requests. |
| XSS | Malicious JavaScript executes in the browser and may steal accessible tokens or perform actions as the user. |

## 2.15 Advantages of JWT Authentication

- Stateless access-token validation is possible.
- Suitable for REST APIs.
- Works well in distributed systems.
- No server-side lookup is required for basic JWT signature validation.
- Supports claims-based authorization.
- Supports short-lived access tokens and refresh-token mechanisms.
- Useful for microservice architectures.
- Compact and URL-safe token format.

## 2.16 Disadvantages of JWT Authentication

- Immediate revocation is difficult with purely stateless access tokens.
- Token theft can allow impersonation until the token expires or is otherwise rejected.
- Signing-key management adds complexity.
- Refresh-token rotation requires additional server-side state.
- Token expiration and renewal need careful implementation.
- JWT payloads are readable unless encryption is separately used.
- Cookie-based JWT authentication may require CSRF protection.
- Large payloads increase request size.

## 2.17 JWT Authentication vs Session-Based Authentication

| Feature | JWT Authentication | Session-Based Authentication |
|---|---|---|
| Authentication mechanism | Signed token | Server-side session |
| Server state | Not required for basic access-token validation | Required |
| Client storage | Token or cookie | Session cookie |
| Validation | Verify signature and claims | Look up session |
| Revocation | More complex for stateless access tokens | Straightforward server-side invalidation |
| Scalability | Stateless validation can simplify distribution | Requires shared session storage or coordination |
| Expiration | JWT expiration claims | Session expiration policy |
| Data | Claims inside token | Session data on server |
| Common use | REST APIs and distributed systems | Traditional web applications |

## 2.18 FastAPI Implementation Consideration

FastAPI provides tools for implementing JWT authentication.

Common components:

| Component | Responsibility |
|---|---|
| FastAPI | API framework |
| SQLModel | Database models and ORM |
| PostgreSQL | Persistent user and refresh-token records |
| PyJWT | JWT encoding and decoding |
| bcrypt / Argon2 | Password hashing |
| HTTPBearer | Extracting bearer credentials |
| Depends | Dependency injection for authentication |
| HTTP Cookies | Transmitting refresh tokens |
| secrets | Generating secure random refresh tokens |

### Important JWT Utility Functions

A typical authentication utility module contains:

```python
hash_pass()
verify_pass()
create_jwt()
decode_access_token()
generate_secure_token()
hash_token()
set_cookie_helper()
get_cookie_helper()
```

Responsibilities:

- `hash_pass()`: Hashes the user's password.
- `verify_pass()`: Verifies a submitted password against its stored hash.
- `create_jwt()`: Generates a signed access JWT.
- `decode_access_token()`: Verifies and decodes an access JWT.
- `generate_secure_token()`: Generates a cryptographically secure opaque refresh token.
- `hash_token()`: Hashes the refresh token before database storage.
- `set_cookie_helper()`: Sets a protected refresh-token cookie.
- `get_cookie_helper()`: Retrieves the refresh-token cookie.

### Typical API Endpoints

| Endpoint | Method | Responsibility |
|---|---|---|
| `/jwt-auth` | POST | Register user |
| `/jwt-auth/login` | POST | Authenticate user and issue tokens |
| `/jwt-auth` | GET | Get current authenticated user |
| `/jwt-auth/refresh` | POST | Rotate refresh token and issue a new access token |
| `/jwt-auth/logout` | POST | Revoke refresh token and clear cookie |

### Database Models

A basic implementation uses two database tables.

**User Table**

```text
User
-----------------
id
username
password
```

**Refresh Token Table**

```text
User_Refresh_Token_Record
-------------------------
id
refresh_token_hash
user_id
created_at
expires_at
revoked_at
```

The relationship is:

```text
User (1) -------- (Many) Refresh Token Records
```

One user can have multiple refresh-token records over time, even if the application permits only one active session.

### Authentication Architecture

```text
                  CLIENT
                     |
                     v
                REGISTER / LOGIN
                     |
                     v
               VERIFY PASSWORD
                     |
                     v
               GENERATE TOKENS
                     |
              +------+------+
              |             |
              v             v
         ACCESS JWT    REFRESH TOKEN
              |             |
              v             v
        JSON Response   HttpOnly Cookie
                            |
                            v
                     Hash and Store in DB
                            |
                            v
                    PROTECTED API REQUEST
                            |
                            v
                    Validate Access JWT
                            |
                            v
                     Access Granted
                            |
                            v
                    ACCESS TOKEN EXPIRES
                            |
                            v
                       POST /refresh
                            |
                            v
                  Validate Refresh Token
                            |
                            v
                   Revoke Previous Token
                            |
                            v
                    Generate New Tokens
```

## 2.19 Important Notes

- JWT stands for JSON Web Token.
- JWT is a token format, not an encryption mechanism.
- A signed JWT is not automatically encrypted.
- Base64URL encoding does not provide confidentiality.
- The JWT signature protects token integrity.
- The `sub` claim identifies the subject, usually the user.
- The `exp` claim determines token expiration.
- Access tokens and refresh tokens have different responsibilities.
- A refresh token does not have to be a JWT.
- Refresh-token rotation helps detect token reuse.
- Passwords must be hashed using a password-hashing algorithm.
- Never store raw refresh tokens in the database when using a hash-based token lookup design.
- Use HTTPS in production.
- Never expose signing secrets in source code.
- A valid JWT does not automatically mean the user has permission to perform every operation.
- Authentication establishes identity; authorization determines access permissions.

## 2.20 Important Terminology

| Term | Meaning |
|---|---|
| JWT | JSON Web Token |
| Header | Contains token metadata and signing algorithm |
| Payload | Contains token claims |
| Signature | Protects token integrity |
| Claim | A statement contained in a JWT |
| Access Token | Credential used to access protected resources |
| Refresh Token | Credential used to obtain new access tokens |
| Token Rotation | Replacing an existing refresh token with a new one |
| Bearer Token | Credential granting access to whoever possesses it |
| HS256 | HMAC-based JWT signing algorithm using SHA-256 |
| RS256 | RSA-based JWT signing algorithm using SHA-256 |
| exp | Token expiration claim |
| sub | Subject claim |
| iss | Issuer claim |
| aud | Audience claim |
| jti | Unique token identifier |
| Revocation | Invalidating a token before its natural expiration |
| Token Reuse Detection | Detecting reuse of an already-rotated refresh token |

---

**Final takeaway:** JWT authentication commonly uses a short-lived access token for API authorization and a longer-lived refresh token for maintaining the authenticated session. Combining JWT signature validation with secure refresh-token storage, rotation, expiration, and revocation provides a practical authentication architecture for modern backend applications.