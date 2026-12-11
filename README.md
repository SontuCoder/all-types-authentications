# Authentication
A Complete Guide to Authentication Methods in Backend Development

## Objective: 
- Understand how authentication works, its different types, implementation approaches, security considerations, and practical use cases.

---

Authentication is a security process used to verify the identity of a user, application, device, or system before granting access to protected resources.

In simple terms, authentication answers:

![Who are you](./Notes/Images/Who%20are%20you.png)

```text
"Who are you?"

For example, when a user logs into an application using an email address and password, the application verifies whether the provided credentials belong to a registered user.
```
---

## Types: 

1.	Basic Authentication - [See in details](./Notes/Basic_Authentication.md)
2.	Session-Based Authentication - [See in details](./Notes/Session_Base_Authentication.md)
3.	JWT Authentication - [See in details](./Notes/JWT_Base_Auth.md)
4.	OAuth 2.0 - [See in details](./Notes/OAuth.md)
6.	OpenID Connect (OIDC)
7.	API Key Authentication
8.	Multi-Factor Authentication (MFA)
9.	Certificate-Based Authentication
10.	Biometric Authentication

## ENV:
```text
DB_URL='you db url'
IsProduction='True/False'
JWT_SECRET_KEY='long Secrate key'
JWT_ALGORITHM='HS256/what ever you want'
ACCESS_TOKEN_EXPIRE_MINUTES='15/30/60/120/...'
REFRESH_TOKEN_EXPIRE_DAYS=''7/15/30/...'
GITHUB_CLIENT_ID=xxxxxxxxxxxx
GITHUB_CLIENT_SECRET=xxxxxxxxxx
GITHUB_CALLBACK_URL=http://localhost:8000/github-auth/callback
SESSION_SECRET=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TOKEN_KEY=xxxxxxxxxxxxxxxxxxxxxxxxx
```
