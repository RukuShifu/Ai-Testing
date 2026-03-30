# Security Considerations

## 1. Authentication

- **JWT tokens** with configurable expiration (default 8 hours)
- **bcrypt** password hashing (passlib + bcrypt)
- Tokens stored client-side in `localStorage`
- OAuth2 password bearer scheme for API access

### Production Checklist
- [ ] Change `SECRET_KEY` in `.env` to a cryptographically random value
- [ ] Set `ACCESS_TOKEN_EXPIRE_MINUTES` to 60 or less
- [ ] Change all default user passwords
- [ ] Set `DEBUG=false`

## 2. API Protection

- All API routes require authentication (JWT Bearer token)
- Role-based access control (RBAC):
  - **Admin**: Full access to all endpoints
  - **Manager**: CRUD on aircraft, inspections, maintenance, reports
  - **Technician**: View assigned inspections, upload photos, limited updates
- Query parameterization via SQLAlchemy ORM (prevents SQL injection)
- Pydantic schema validation on all inputs

## 3. Data Validation

- Request body validation via Pydantic schemas with type enforcement
- File upload validation:
  - Content-type whitelist (JPEG, PNG, WebP only)
  - File size limit (50MB max)
  - UUID-based file naming (prevents path traversal)
- User input sanitization through ORM parameterized queries

## 4. Access Control Matrix

| Resource | Admin | Manager | Technician |
|---|---|---|---|
| Users CRUD | ✅ | Read only | ❌ |
| Aircraft CRUD | ✅ | ✅ | Read only |
| Inspections CRUD | ✅ | ✅ | Own only |
| Photo Upload | ✅ | ✅ | ✅ (own inspections) |
| AI Detection | ✅ | ✅ | ✅ |
| Report Generation | ✅ | ✅ | ❌ |
| Dashboard | ✅ | ✅ | ❌ |
| Maintenance CRUD | ✅ | ✅ | Own jobs only |
| Predictive AI | ✅ | ✅ | Read only |

## 5. Network Security

- CORS restricted to specific origins (configured in `.env`)
- Nginx reverse proxy adds security headers:
  - `X-Frame-Options: SAMEORIGIN`
  - `X-Content-Type-Options: nosniff`
  - `X-XSS-Protection: 1; mode=block`
- Use Tailscale or Cloudflare Tunnel for encrypted remote access (avoid direct port exposure)

## 6. File Storage Security

- Uploaded files stored with UUID names (no user-controlled filenames on disk)
- File type verification by `Content-Type` header
- Upload directory outside web root when using Nginx

## 7. Production Hardening

```bash
# Generate strong secret key
python -c "import secrets; print(secrets.token_urlsafe(64))"

# Set in .env
SECRET_KEY=<generated-key>
DEBUG=false
```

## 8. Recommendations for Full Production

- Add HTTPS via Let's Encrypt (certbot) or Cloudflare
- Implement rate limiting (e.g., slowapi for FastAPI)
- Add audit logging for sensitive operations
- Regular database backups
- Rotate JWT secrets periodically
- Use PostgreSQL instead of SQLite for concurrent access
- Implement 2FA for admin accounts
