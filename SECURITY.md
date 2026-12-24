# Security Policy

- Never commit `.env` files, API keys, database passwords, or tokens.
- Report security vulnerabilities responsibly to the repository maintainers.
- All authenticated endpoints enforce JWT verification, RBAC permissions (`HasRBACPermission`), and object-level isolation (`IsOwnerOrPrivileged`).
