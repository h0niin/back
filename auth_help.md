1. install dependencies
2. update models: User
3. update schemas: UserCreate
4. create schema: Token
5. settings (config.py): load secret_key, alg, expiry; create .env
6. password hashing: get_pwd_hash(), verify_pwd()[pwdlib[argon2]]
7. access token: create_access_token(), verify_access_token() [jwt]
8. auth dependencies: get_current_user(), get_current_active_user() [ouath2]
9. /auth/register endpoint: register()
10. /auth/login endpoint: login_for_access_token()
11. /auth/me endpoint: return curr_user
12. modify all users and posts routers accordingly
