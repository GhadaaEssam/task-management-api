# Supabase Logout: Python SDK Investigation & Solution

## 1. The Problem

As part of Stage 4 — Middleware Protection & Logout, the requirement was to implement:

`POST /auth/logout`

The endpoint should:
- Require an authenticated user.
- Extract the access token from the Authorization header.
- Call Supabase's sign-out method.
- Return HTTP `204 No Content` when logout succeeds.

The assignment provided this example:

```javascript
supabase.auth.signOut(token)
```

However, this is JavaScript SDK syntax. Our backend uses the **Supabase Python SDK (version 2.34.1)**, whose API is different.

Instead of assuming the same method and parameters exist in Python, we investigated the installed SDK.

---

## 2. Investigating the Python SDK

We used Python's built-in `inspect` module to examine the SDK.

### 2.1 Inspecting the regular `sign_out()` method

First, we inspected its function signature:

```powershell
docker compose exec app python -c "import inspect; from app.database.supabase import supabase; print(inspect.signature(supabase.auth.sign_out))"
```

Output:

```python
(options: 'SignOutOptions | None' = None) -> 'None'
```

**What did we learn?**

The Python `sign_out()` method accepts an optional configuration object, not an access token.

Therefore, this wouldn't work as expected:

```python
supabase.auth.sign_out(token)
```

### 2.2 Inspecting the implementation

Next, we inspected the actual source code:

```powershell
docker compose exec app python -c "import inspect; from supabase_auth._sync.gotrue_client import SyncGoTrueClient; print(inspect.getsource(SyncGoTrueClient.sign_out))"
```

We discovered that the method internally:

1. Retrieves the current session using `self.get_session()`.
2. Extracts the access token from that session.
3. Calls the admin sign-out method to revoke the session.
4. Removes the session from local storage.

An important part of the implementation:

```python
access_token = session.access_token if session else None

if access_token:
    self.admin.sign_out(access_token, scope)
```

**Why is this a problem for our backend?**

Our FastAPI application uses a shared Supabase client to serve multiple users.

We shouldn't rely on a globally stored current session to identify which user is logging out. We need to explicitly use the access token belonging to the user making the request.

---

## 3. Discovering the Correct Method

We investigated the admin sign-out method:

```powershell
docker compose exec app python -c "import inspect; from app.database.supabase import supabase; print(inspect.signature(supabase.auth.admin.sign_out))"
```

Output:

```python
(jwt: 'str', scope: 'SignOutScope' = 'global') -> 'None'
```

This is what we needed!

Unlike the regular `sign_out()` method, the admin method accepts the user's JWT directly.

The Python equivalent suitable for our backend is:

```python
supabase_admin.auth.admin.sign_out(token)
```

### Parameters

| Parameter | Description |
|---|---|
| `jwt` | The authenticated user's access token |
| `scope` | Determines which sessions to revoke |
| Default scope | `global` |

The default `global` scope revokes all sessions belonging to that user.

---

## 4. Why We Need a Separate Admin Client

The admin API performs privileged operations and requires a Supabase service-role/secret key.

Our existing client uses the publishable key:

```env
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_publishable_key
```

We need a separate server-side client using:

```env
SUPABASE_SERVICE_ROLE_KEY=your_service_role_or_secret_key
```

The two clients serve different purposes:

| Client | Responsibility |
|---|---|
| Regular Supabase client | Signup, login, and user verification |
| Admin Supabase client | Privileged operations such as session revocation |

The admin key must:
- Remain on the backend.
- Never be exposed to frontend applications.
- Never be returned in API responses.
- Never be committed to Git.
- Be stored in environment variables.

Add the variable name (without its value) to `.env.example`.

---

## 5. Important Security Consideration

Supabase access tokens are JWTs.

Revoking a user's session does not necessarily invalidate an already-issued access-token JWT immediately.

Access tokens generally remain valid until their expiration. Session revocation prevents continued use of the revoked session, particularly its refresh token.

Therefore, our protected endpoints must continue verifying access tokens through:

```python
supabase.auth.get_user(token)
```

We should not assume that calling logout instantly makes every previously issued access token unusable.

---

## 6. Final Architecture

The intended logout flow:

```text
Client
  |
  | POST /auth/logout
  | Authorization: Bearer <access_token>
  |
  v
FastAPI Authentication Dependency
  |
  | Extract token
  | Verify token with Supabase
  |
  v
Authenticated User
  |
  v
Logout Endpoint
  |
  | supabase_admin.auth.admin.sign_out(token)
  |
  v
HTTP 204 No Content
```

The reusable authentication dependency handles verification, so the logout endpoint doesn't need to repeat token extraction and validation.

---

## 7. Commands Used During Investigation

For future reference:

**Inspect a function's signature:**

```python
inspect.signature(function)
```

**Inspect a function's source code:**

```python
inspect.getsource(function)
```

**Check installed package versions:**

```powershell
docker compose exec app pip show supabase
```

**Inspect the regular logout method:**

```powershell
docker compose exec app python -c "import inspect; from app.database.supabase import supabase; print(inspect.signature(supabase.auth.sign_out))"
```

**Inspect the admin logout method:**

```powershell
docker compose exec app python -c "import inspect; from app.database.supabase import supabase; print(inspect.signature(supabase.auth.admin.sign_out))"
```

---

## 8. Key Takeaways

1. SDKs written in different languages may expose different methods and parameters, even when they interact with the same service.
2. Never assume that JavaScript SDK examples can be copied directly into Python.
3. Python's `inspect` module helps investigate unfamiliar libraries without guessing.
4. Understanding a method's implementation is sometimes as important as understanding its signature.
5. Shared clients in multi-user backends require careful handling of user-specific sessions.
6. Privileged admin operations should use a separate server-side client with securely stored credentials.

**Main lesson:** We solved the SDK mismatch by inspecting the actual installed Python implementation, understanding its session behavior, and identifying the admin method that accepts an explicit user JWT.