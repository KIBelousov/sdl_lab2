CREATE DATABASE lab1 LC_COLLATE='ru_RU.UTF-8' LC_CTYPE='ru_RU.UTF-8' TEMPLATE=template0;
ALTER SYSTEM SET password_encryption='scram-sha-256';
SELECT pg_reload_conf();
CREATE USER labuser WITH PASSWORD 'labpass';
GRANT CONNECT ON DATABASE lab1 TO labuser;
\connect lab1
GRANT USAGE ON SCHEMA public TO labuser;
