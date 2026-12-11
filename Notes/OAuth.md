# **2. OAuth 2.0 (Open Authorization)**

Authentication & Authorization Concepts

## **2.1 Introduction**

OAuth 2.0 is an authorization framework that allows an application to access resources belonging to a user on another service without requiring the user to share their password with that application.

Instead of sharing credentials, the user grants permission to the application. The application receives an **Access Token**, which it uses to access protected resources on behalf of the user.

For example:

Suppose you want to connect your GitHub account to a third-party application.

- You click **Login with GitHub** or **Connect GitHub**.
- GitHub asks you to authorize the application.
- You grant the requested permissions.
- GitHub provides an Access Token to the application.
- The application uses that token to access permitted GitHub resources.

> **Important:** OAuth 2.0 is primarily an authorization framework, not an authentication protocol. OpenID Connect (OIDC) adds an identity layer on top of OAuth 2.0 to provide authentication.

## **2.2 Why OAuth 2.0 Is Used**

OAuth 2.0 is commonly used when:

- Allowing third-party applications to access user resources.
- Connecting applications with Google, GitHub, Facebook, etc.
- Accessing protected APIs without sharing passwords.
- Implementing delegated authorization.
- Building integrations between different applications.
- Providing controlled access through scopes and permissions.

## **2.3 Important OAuth 2.0 Terminology**

OAuth 2.0 defines four main roles.

| Role                 | Description                                                                                |
| -------------------- | ------------------------------------------------------------------------------------------ |
| Resource Owner       | The user who owns the protected resources.                                                 |
| Client               | The application requesting permission to access resources.                                 |
| Authorization Server | The server that authenticates the resource owner, obtains authorization and issues tokens. |
| Resource Server      | The server hosting protected resources and validating access tokens.                       |

**Example using GitHub:**

| OAuth Role           | GitHub Example               |
| -------------------- | ---------------------------- |
| Resource Owner       | GitHub user                  |
| Client               | Your FastAPI application     |
| Authorization Server | GitHub authorization service |
| Resource Server      | GitHub REST API              |

## **2.4 How OAuth 2.0 Works**

[Everything you need to know about Social Logins with Webflow | Memberstack](https://images.openai.com/static-rsc-4/GNgatPPLs9SNdehRIvE5wJm6YQaX5_kGhzNdpR6uO1XlZYNtAj1A_IKveNGSJLIV2zeCwsEG-vbSt_5ZQaC85lvl8Z6dFMw5QiuWDcyyPU6iGbfIMP-5rKlN7NrfrxMG68Itd7A3_27BgVd8loHNinAdMLBWnZrxodN41VVFYoE?purpose=inline)


The Authorization Code Flow involves these steps:

1. **Client Request:** The application redirects the user to the authorization server.
2. **User Authentication:** The user signs in to the authorization server.
3. **Authorization Request:** The server displays the requested permissions (scopes).
4. **User Consent:** The user approves or denies the requested permissions.
5. **Authorization Code:** The authorization server redirects the user to the application's callback URL with an authorization code.
6. **Token Exchange:** The application sends the authorization code and its client credentials to the authorization server.
7. **Access Token:** The authorization server validates the request and returns an access token.
8. **Resource Request:** The application sends the access token to the resource server.
9. **Token Validation:** The resource server validates the token and checks its permissions.
10. **Resource Response:** If authorized, the resource server returns the requested data.

> **Important:** The authorization code is exchanged for an access token. The application should not use the authorization code directly to access protected resources.

## **2.5 Understanding OAuth 2.0 Tokens**

OAuth 2.0 uses tokens to grant access to protected resources.

### **Access Token**

An Access Token is a credential that allows a client application to access protected resources on behalf of a resource owner.

Example:

```
access_token = "gho_xxxxxxxxxxxxxxxxxxxx"
```

It is sent in the HTTP Authorization header:

```
Authorization: Bearer ACCESS_TOKEN
```

### **Refresh Token**

A Refresh Token is a credential that can be used to obtain a new Access Token when the current one expires, provided the authorization server supports and permits refresh tokens.

Example:

```
{
  "access_token": "new_access_token",
  "token_type": "Bearer",
  "expires_in": 3600,
  "refresh_token": "new_refresh_token"
}
```

### **Authorization Code**

An Authorization Code is a temporary credential issued after the user grants authorization.

It is exchanged for an Access Token.

> **Important:** Not every OAuth provider issues refresh tokens. Token formats, lifetimes and refresh behavior depend on the provider.

## **2.6 Understanding OAuth Scopes**

Scopes define what permissions the client application requests from the resource owner.

For example, a GitHub application might request:

```
read:user
repo
```

| Scope       | Purpose                                                                      |
| ----------- | ---------------------------------------------------------------------------- |
| `read:user` | Read user profile information.                                               |
| `repo`      | Access repositories, including private repositories, with broad permissions. |

The user can review and approve the permissions requested by the application.

**Important:** Request only the permissions your application actually needs. OAuth scopes are provider-specific.

## **2.7 OAuth 2.0 Authorization Code Flow – HTTP Example**

### **Step 1: Authorization Request**

The client redirects the user to the authorization server.

```
GET https://github.com/login/oauth/authorize
    ?client_id=YOUR_CLIENT_ID
    &redirect_uri=http://localhost:8000/callback
    &scope=read:user
    &state=RANDOM_STATE
```

### **Step 2: Authorization Server Redirect**

After the user grants permission, GitHub redirects the user to the callback URL.

```
GET /callback?code=TEMPORARY_AUTHORIZATION_CODE&state=RANDOM_STATE
```

### **Step 3: Exchange Authorization Code for Access Token**

The client sends a request to the authorization server.

```
POST https://github.com/login/oauth/access_token
Accept: application/json
Content-Type: application/x-www-form-urlencoded
```

Request body:

```
client_id=YOUR_CLIENT_ID
client_secret=YOUR_CLIENT_SECRET
code=TEMPORARY_AUTHORIZATION_CODE
redirect_uri=http://localhost:8000/callback
```

### **Step 4: Authorization Server Response**

```
{
  "access_token": "gho_xxxxxxxxxxxxxxxxxxxx",
  "token_type": "bearer",
  "scope": "read:user"
}
```

### **Step 5: Access Protected Resource**

The client sends the access token to the resource server.

```
GET https://api.github.com/user
Authorization: Bearer gho_xxxxxxxxxxxxxxxxxxxx
Accept: application/vnd.github+json
```

### **Step 6: Resource Server Response**

```
{
  "login": "SontuCoder",
  "id": 167627379,
  "avatar_url": "https://avatars.githubusercontent.com/u/167627379?v=4",
  "public_repos": 10,
  "followers": 5
}
```

*Example response structure; values are illustrative.*

## **2.8 Advantages**

- Users do not need to share their passwords with third-party applications.
- Supports delegated authorization.
- Provides controlled access through scopes.
- Supports multiple authorization flows.
- Enables integration between different applications.
- Supports token expiration and refresh mechanisms where implemented by the provider.
- Widely used for third-party API integrations.

## **2.9 Disadvantages**

- More complex to implement than Basic Authentication.
- Requires authorization server integration.
- Token storage and management require careful security.
- Incorrect scope configuration can grant excessive permissions.
- Token expiration and revocation must be handled.
- Redirect URI and state validation must be implemented correctly.
- Different providers may implement OAuth features differently.

## **2.10 OAuth 2.0 Grant Types**

OAuth 2.0 defines different authorization grant types for different application scenarios.

| Grant Type                   | Use Case                                                                                 |
| ---------------------------- | ---------------------------------------------------------------------------------------- |
| Authorization Code           | Web applications and user-delegated authorization.                                       |
| Authorization Code with PKCE | Public clients and modern applications; recommended for most authorization-code clients. |
| Client Credentials           | Machine-to-machine communication without a user acting as the resource owner.            |
| Device Authorization Grant   | Devices with limited input capabilities.                                                 |
| Refresh Token Grant          | Obtaining a new access token using a refresh token.                                      |

## **2.11 OAuth 2.0 vs OpenID Connect (OIDC)**

These two concepts are related but have different purposes.

| OAuth 2.0                                  | OpenID Connect                                    |
| ------------------------------------------ | ------------------------------------------------- |
| Authorization framework                    | Identity and authentication layer                 |
| Grants access to protected resources       | Provides information about the authenticated user |
| Uses Access Tokens                         | Uses ID Tokens in addition to OAuth tokens        |
| Answers: What can this application access? | Answers: Who is the authenticated user?           |

**Example:**

- OAuth 2.0: Allow an application to read your GitHub repositories.
- OpenID Connect: Allow an application to verify your identity using an identity provider.

## **2.12 Real-World Example**

Suppose you connect your GitHub account to a developer dashboard.

[OAuth | RedwoodJS Docs](https://images.openai.com/static-rsc-4/gE6xfP6Jxvrj_9N98Cn7puLf8pZBEgFPGln_63YpqPxk0RjfkRq6lWO2bFiIlSaTHDRyJzMDhNtzxUxEDfVhk3g1TiXYJXQ5FYNEzMsfMDz_PX1OWlqWddr520i19sO1GoSRirbSuQ6OUyC3EoJdKKDBEUNy6BG1_u82Z-_jQDk?purpose=inline)

1. You click **Connect GitHub**.
2. GitHub displays the requested permissions.
3. You approve access.
4. GitHub redirects to your FastAPI callback with an authorization code.
5. FastAPI exchanges the code for an access token.
6. FastAPI encrypts and stores the token in PostgreSQL.
7. FastAPI decrypts the token when it needs to call GitHub APIs.
8. GitHub returns the permitted profile and repository information.

This is an example of delegated authorization using OAuth 2.0.

## **2.13 Security Best Practices**

- Always use HTTPS in production.
- Validate the `state` parameter to prevent CSRF attacks.
- Use PKCE where applicable.
- Keep the client secret on the backend.
- Encrypt access and refresh tokens at rest.
- Never expose tokens in API responses or logs.
- Request minimum required scopes.
- Validate redirect URIs.
- Handle token expiration and revocation.
- Use secure session management.
